"""X22. Retained vs. transient Python allocations, outside all latency runs."""

import gc
import json
import tracemalloc
from importlib.metadata import version

import pytest
from homeassistant.components import conversation

from custom_components.friday_local.conversation import _reply_content


def measure(factory, size):
    """Allocate distinct assistant messages, then retain one public view of them."""
    if tracemalloc.is_tracing():
        pytest.skip("This diagnostic needs its own Python process without an active allocation trace")
    texts = tuple(f"Das Licht ist ausgeschaltet. {i}" for i in range(size))
    for text in texts[:64]:
        factory(text).as_dict()
    before = gc.isenabled(), gc.get_threshold()
    tracemalloc.start(1)
    try:
        initial = tracemalloc.get_traced_memory()[0]
        messages = [factory(text) for text in texts]
        retained = tracemalloc.get_traced_memory()[0] - initial
        display = [item.as_dict() for item in messages]
        together = tracemalloc.get_traced_memory()[0] - initial
        assert all(
            row["content"] is text
            and item.content is text
            and row == conversation.AssistantContent.as_dict(item)
            for item, text, row in zip(messages, texts, display, strict=True)
        )
        return dict(n=size, replies=retained, with_display=together, display_delta=together - retained)
    finally:
        tracemalloc.stop()
        assert before == (gc.isenabled(), gc.get_threshold())


@pytest.mark.parametrize("reverse", [False, True])
def test_display_storage(reverse):
    agent = "conversation.memory_probe"
    factories = {
        "native": lambda text: conversation.AssistantContent(agent_id=agent, content=text),
        "friday": lambda text: _reply_content(agent, text, None),
    }
    names = list(factories)
    if reverse:
        names.reverse()
    observations = {name: measure(factories[name], 2000) for name in names}
    print(
        "MEM26",
        json.dumps(dict(ha=version("homeassistant"), reverse=reverse, samples=observations)),
        flush=True,
    )
