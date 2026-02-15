"""Stub LLM provider: topic + script generation (no real API)."""

import uuid
from domain.interfaces import LLMProvider
from domain.models import Script, Topic


class StubLLMProvider(LLMProvider):
    """Returns fake topic and script for workflow testing."""

    def __init__(self, config=None) -> None:
        """Accept config for registry compatibility; ignored."""
        self._config = config

    def generate_topic(self, language: str) -> Topic:
        return Topic(
            id=str(uuid.uuid4()),
            text="Stub topic: The power of small habits",
            language=language,
        )

    def generate_script(self, topic: Topic, language: str) -> Script:
        return Script(
            content="This is a stub storytelling script. Replace with real LLM output.",
            language=language,
            segment_count=1,
        )
