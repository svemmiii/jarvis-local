"""Native conversation platform using the authenticated turn."""

import asyncio
from dataclasses import replace
from uuid import uuid4

from homeassistant.components import conversation
from homeassistant.helpers import intent
from homeassistant.helpers.chat_session import async_get_chat_session

from .access import allows_purpose
from .const import MAX_REQUEST_BYTES
from .history import chat_turn, digest
from .intents import STOP, clean


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([FridayAgent(entry)])


class FridayAgent(conversation.ConversationEntity, conversation.AbstractConversationAgent):
    _attr_should_poll = False
    _attr_has_entity_name = True
    _attr_supports_streaming = True

    def __init__(self, entry):
        self.history_epoch = uuid4().hex
        self.active_sessions = {}
        self.entry = entry
        self.rt = entry.runtime_data
        self._attr_unique_id = entry.entry_id
        self._attr_name = entry.title

    @property
    def supported_languages(self) -> list[str]:
        return ["de", "en"]

    @property
    def supported_features(self):
        return (
            conversation.ConversationEntityFeature.CONTROL
            if any(
                g.level == 2
                and (item := self.rt.catalog.items.get(key))
                and item.identity == g.identity
                and item.physical
                and not item.excluded
                and allows_purpose(item, g.purpose)
                for key, g in self.rt.db.grants.items()
            )
            else conversation.ConversationEntityFeature(0)
        )

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        conversation.async_set_agent(self.hass, self.entry, self)
        self.async_on_remove(self.rt.listen("rights", self.async_write_ha_state))

    async def async_will_remove_from_hass(self):
        conversation.async_unset_agent(self.hass, self.entry)
        await super().async_will_remove_from_hass()

    async def async_process(self, user_input):
        cid = user_input.conversation_id
        if (
            cid in self.active_sessions
            and len(user_input.text) <= MAX_REQUEST_BYTES
            and clean(user_input.text) in STOP
        ):
            # Core serializes chat-log writers. A separate Stop only needs the
            # authenticated session and the runtime's actor/channel checks.
            with async_get_chat_session(self.hass, cid, context=user_input.context) as session:
                text, ask = await self.rt.handle(user_input, session.conversation_id)
                return self._result(user_input, session.conversation_id, text, ask)
        return await super().async_process(user_input)

    async def _async_handle_message(self, user_input, chat_log):
        cid = chat_log.conversation_id
        self.active_sessions[cid] = self.active_sessions.get(cid, 0) + 1
        try:
            with chat_turn(
                chat_log, user_input.text, self.entry.entry_id, self.entity_id, self.history_epoch
            ) as turn:
                if self.rt.settings["cold"] and chat_log.delta_listener:
                    return await self._cold_reply(user_input, chat_log, turn)
                text, ask = await self.rt.handle(user_input, cid)
        finally:
            self.active_sessions[cid] -= 1
            if not self.active_sessions[cid]:
                del self.active_sessions[cid]
        chat_log.async_add_assistant_content_without_tools(
            conversation.AssistantContent(agent_id=self.entity_id, content=text, native=turn.mark)
        )
        return self._result(user_input, cid, text, ask)

    async def _cold_reply(self, user_input, chat_log, turn):
        """One native HA stream can carry a startup notice and the verified answer."""
        cid = chat_log.conversation_id
        turn.progress = asyncio.Event()
        notice = self.rt.messages(user_input.language).say("cold_notice") + " "
        worker = asyncio.create_task(self.rt.handle(user_input, cid))
        signal = asyncio.create_task(turn.progress.wait())
        try:
            done, _ = await asyncio.wait((worker, signal), return_when=asyncio.FIRST_COMPLETED)
            if worker in done:
                text, ask = worker.result()
                chat_log.async_add_assistant_content_without_tools(
                    conversation.AssistantContent(agent_id=self.entity_id, content=text, native=turn.mark)
                )
            else:

                async def deltas():
                    yield {"role": "assistant"}
                    yield {"content": notice}
                    final, _ = await worker
                    mark = (
                        replace(turn.mark, pair=digest(turn.user, notice + final), prefix=notice)
                        if turn.mark
                        else None
                    )
                    yield {"content": final, "native": mark}

                async for _ in chat_log.async_add_delta_content_stream(self.entity_id, deltas()):
                    pass
                text, ask = worker.result()
            return self._result(user_input, cid, text, ask)
        finally:
            signal.cancel()
            worker.cancel()
            await asyncio.gather(signal, worker, return_exceptions=True)

    def _result(self, user_input, cid, text, ask):
        response = intent.IntentResponse(language=self.rt.messages(user_input.language).lang)
        response.async_set_speech(text)
        return conversation.ConversationResult(
            response=response, conversation_id=cid, continue_conversation=ask
        )
