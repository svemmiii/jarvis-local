"""Native conversation platform using the authenticated turn."""

import asyncio
from contextvars import ContextVar
from dataclasses import dataclass
from time import monotonic
from uuid import uuid4

from homeassistant.components import conversation
from homeassistant.helpers import intent
from homeassistant.helpers.chat_session import async_get_chat_session
from homeassistant.util.read_only_dict import ReadOnlyDict

from .access import allows_purpose
from .const import MAX_REQUEST_BYTES
from .history import chat_turn
from .intents import STOP, clean


@dataclass(frozen=True, init=False)
class _TextReply(conversation.AssistantContent):
    """Plain replies have one read-only public representation for their HA lifetime.

    Never keep a second history or a reference to the runtime. Only HA's own
    public fields are visible to subscribers. Private marks, tool content and
    streamed messages stay on the ordinary AssistantContent path.
    """

    # Keep the inherited dictionary for frozen dataclass copies. An explicit
    # empty slot declaration makes orjson read the public dataclass fields
    # instead of serializing only the instance dictionary's private _fields.
    __slots__ = ()

    def __init__(self, agent_id, content=None, thinking_content=None, tool_calls=None, native=None):
        # Match the Core constructor for dataclasses.replace(). Our normal
        # factory never creates a specialised reply for tools or private marks.
        source = conversation.AssistantContent(
            agent_id=agent_id,
            content=content,
            thinking_content=thinking_content,
            tool_calls=tool_calls,
            native=native,
        )
        object.__setattr__(self, "_fields", ReadOnlyDict(source.as_dict()))
        if thinking_content is not None or tool_calls is not None or native is not None:
            object.__setattr__(self, "thinking_content", thinking_content)
            object.__setattr__(self, "tool_calls", tool_calls)
            object.__setattr__(self, "native", native)

    @property
    def agent_id(self):
        return self._fields["agent_id"]

    @property
    def content(self):
        return self._fields.get("content")

    @property
    def created(self):
        return self._fields["created"]

    def as_dict(self):
        if self.tool_calls is not None or self.thinking_content is not None or self.native is not None:
            return super().as_dict()
        return self._fields


def _reply_content(agent_id, text, mark):
    if mark is None and type(text) is str and type(agent_id) is str:
        reply = _TextReply(agent_id, text)
        fields = reply.as_dict()
        if fields.keys() == {"agent_id", "content", "role", "created"} and fields["role"] == "assistant":
            return reply
    return conversation.AssistantContent(agent_id=agent_id, content=text, native=mark)


def _standalone_text():
    """Never bypass the caller's active HA chat or stream.

    Only inspect the context marker for presence. On a Core without the
    marker, always use the normal conversation entity path.
    """
    current = getattr(getattr(conversation, "chat_log", None), "current_chat_log", None)
    return isinstance(current, ContextVar) and current.get() is None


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
        # HA may read this property on each turn. Iterating all grants via
        # ChainMap would materialize every sensor key even in a read-only home.
        catalog = self.rt.catalog
        saved, automatic = self.rt.db.grants, self.rt.automatic
        ids = catalog.control_ids
        if not automatic and len(saved) < len(ids):
            ids = saved
        return (
            conversation.ConversationEntityFeature.CONTROL
            if any(
                (g := saved.get(key) or automatic.get(key))
                and g.level == 2
                and (item := self.rt.catalog.items.get(key))
                and item.identity == g.identity
                and item.physical
                and not item.excluded
                and allows_purpose(item, g.purpose)
                for key in ids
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
        if (
            cid
            and cid not in self.active_sessions
            and not user_input.satellite_id
            and not user_input.device_id
            and self.rt.dialogs.replay_full()
            and len(user_input.text) <= MAX_REQUEST_BYTES
            and clean(user_input.text) not in STOP
            and _standalone_text()
        ):
            # A refused text request needs a reply, not another full snapshot
            # of the preceding chat. HA still checks the session owner first.
            with async_get_chat_session(self.hass, cid, context=user_input.context) as session:
                received = monotonic()
                reply = await self.rt.handle(
                    user_input, session.conversation_id, rejection_only=True, received=received
                )
                if reply is not None:
                    return self._result(user_input, session.conversation_id, *reply)
                # The oldest replay key expired during authentication. Open one
                # native chat and keep the original deadline and Stop ordering.
                with conversation.async_get_chat_log(self.hass, session, user_input) as log:
                    return await self._async_handle_message(user_input, log, received=received)
        return await super().async_process(user_input)

    async def _async_handle_message(self, user_input, chat_log, *, received=None):
        cid = chat_log.conversation_id
        self.active_sessions[cid] = self.active_sessions.get(cid, 0) + 1
        try:
            with chat_turn(
                chat_log, user_input.text, self.entry.entry_id, self.entity_id, self.history_epoch
            ) as turn:
                if chat_log.delta_listener:
                    return await self._cold_reply(user_input, chat_log, turn)
                text, ask = await self.rt.handle(user_input, cid, received=received)
        finally:
            self.active_sessions[cid] -= 1
            if not self.active_sessions[cid]:
                del self.active_sessions[cid]
        chat_log.async_add_assistant_content_without_tools(_reply_content(self.entity_id, text, turn.mark))
        return self._result(user_input, cid, text, ask)

    async def _cold_reply(self, user_input, chat_log, turn):
        """One native HA stream can carry a startup notice and the verified answer."""
        cid = chat_log.conversation_id
        turn.progress = asyncio.Event()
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
                # HA's thinking channel is separate from spoken content. Never
                # stream a second copy of the final response into the client.
                if chat_log.delta_listener and not worker.done():
                    notice = self.rt.messages(user_input.language).say(turn.progress_key)
                    chat_log.delta_listener(chat_log, {"role": "assistant", "thinking_content": notice})
                    turn.progress_sent = True
                text, ask = await worker
                chat_log.async_add_assistant_content_without_tools(
                    conversation.AssistantContent(agent_id=self.entity_id, content=text, native=turn.mark)
                )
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
