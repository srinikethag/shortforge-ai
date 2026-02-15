"""PromptFactory: versioned prompt builders. No prompt text in providers."""

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from domain.models import Topic


class ScriptPromptBuilder(Protocol):
    """Builds prompts for topic and script generation. Version-specific."""

    def build_topic_prompt(self, language: str) -> str:
        """Prompt for generating a single short-video topic."""
        ...

    def build_script_prompt(
        self, topic: "Topic", language: str, target_duration: int = 60
    ) -> str:
        """Prompt for generating storytelling script from topic. target_duration in seconds."""
        ...


class _V1PromptBuilder:
    """v1: Hybrid Storytelling. Structured for stable subtitle/TTS timing."""

    def build_topic_prompt(self, language: str) -> str:
        return f"""Generate exactly one short, engaging topic idea for a 30-60 second vertical short-form video.
Language for the topic context: {language}.
Reply with only the topic text, one line, no quotes, no numbering."""

    def build_script_prompt(
        self, topic: "Topic", language: str, target_duration: int = 60
    ) -> str:
        return f"""Write a short storytelling script for a vertical short-form video (about {target_duration} seconds when read aloud).

Topic: {topic.text}
Language: {language}

STRUCTURE RULES (follow exactly):
- Return only plain text. No headings. No bullet points.
- No introduction like "Here is your script" or similar.
- Use 5–8 short sentences.
- Put each sentence on a new line.
- Conversational tone.
- Emotional hook in the first sentence.
- Light explanation in the middle.
- Clear transformation or twist in the ending.

Do not add any extra text outside the script. No markdown, no numbering, no formatting markers. Reply with only the script lines."""


class _V2PromptBuilder:
    """v2: Pure Emotional. Short punchy lines, high tension."""

    def build_topic_prompt(self, language: str) -> str:
        return f"""Generate exactly one short, high-impact topic idea for a 30-60 second vertical short-form video.
Language for the topic context: {language}.
Reply with only the topic text, one line, no quotes, no numbering."""

    def build_script_prompt(
        self, topic: "Topic", language: str, target_duration: int = 60
    ) -> str:
        return f"""Write a short emotional script for a vertical short-form video (about {target_duration} seconds when read aloud).

Topic: {topic.text}
Language: {language}

STRUCTURE RULES (follow exactly):
- Strong shock opening.
- High tension buildup.
- Short punchy sentences.
- 6–10 lines max.
- No explanations.
- Put each sentence on a new line.
- No extra commentary.

Do not add any extra text outside the script. No markdown, no numbering, no formatting markers. Reply with only the script lines."""


_REGISTRY: dict[str, type] = {
    "v1": _V1PromptBuilder,
    "v2": _V2PromptBuilder,
}


class PromptFactory:
    """Factory for versioned prompt builders (A/B testing)."""

    @staticmethod
    def get(version: str) -> ScriptPromptBuilder:
        """Return prompt builder for the given version (e.g. v1, v2). Default v1."""
        builder_cls = _REGISTRY.get(version.lower()) or _REGISTRY["v1"]
        return builder_cls()
