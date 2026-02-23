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

    def build_visual_keyword_prompt(self, topic: "Topic") -> str:
        """Prompt for generating visual keywords for stock video search."""
        ...


class _V1PromptBuilder:
    """v1.2: Smart Dramatic Hybrid – High retention, curiosity-driven."""

    def build_topic_prompt(self, language: str) -> str:
        return f"""Generate exactly ONE curiosity-driven topic idea for a high-retention vertical short-form video.

        Language: {language}

        Rules:
        - Must feel surprising, bold, or thought-provoking.
        - Avoid generic phrasing like "क्या आप जानते हैं".
        - Make it feel scroll-stopping.
        - One single line only.
        - No quotes. No numbering.

        Reply with only the topic text."""
    

    def build_script_prompt(
        self, topic: "Topic", language: str, target_duration: int = 45
    ) -> str:
        return f"""Write a {target_duration}-second high-retention YouTube Shorts script.

        Topic: {topic.text}
        Language: {language}

        STRICT RULES:
        - Do NOT start with generic curiosity questions.
        - First line must be a strong pattern interrupt (surprising or contradictory statement).
        - 6–8 lines only.
        - One short sentence per line.
        - No long descriptive listing.
        - No textbook tone.
        - No markdown.
        - No numbering.
        - No extra commentary.

        STRUCTURE:
        Line 1: Pattern interrupt.
        Line 2–3: Build curiosity and tension.
        Line 4–5: Introduce contrast or unexpected angle.
        Line 6: Reveal or twist.
        Line 7–8: Strong reflective or emotional close.

        Make it feel like a discovery unfolding.
        Create emotional rhythm, not neutral explanation.

        Return only the script lines."""

    def build_visual_keyword_prompt(self, topic: "Topic") -> str:
        return f"""Extract 3 to 6 short, concrete, English visual keywords suitable for stock video search.

        Topic:
        {topic.text}

        Rules:
        - English only
        - Nouns or short noun phrases
        - No explanation
        - Comma separated
        - Avoid abstract words
        - Focus on visual elements

        Example:
        brain, aging person, thinking face, time lapse, psychology

        Reply with only comma-separated keywords."""


class _V2PromptBuilder:
    """v2.2: High Shock Emotional – Punchy, dramatic, scroll-stopping."""

    def build_topic_prompt(self, language: str) -> str:
        return f"""Generate exactly ONE bold, high-impact topic idea for a viral short-form video.

Language: {language}

Rules:
- Must feel shocking or emotionally intense.
- Avoid generic phrasing.
- One line only.
- No quotes.
- No numbering.

Reply with only the topic text."""
    

    def build_script_prompt(
        self, topic: "Topic", language: str, target_duration: int = 45
    ) -> str:
        return f"""Write a {target_duration}-second dramatic, high-energy YouTube Shorts script.

        Topic: {topic.text}
        Language: {language}

        STRICT RULES:
        - First line must stop scrolling immediately.
        - 6–10 very short lines.
        - One sentence per line.
        - Build tension quickly.
        - Include one strong twist.
        - Avoid explanation-heavy tone.
        - No listing style.
        - No markdown.
        - No numbering.
        - No extra commentary.

        Make it bold, mysterious, and emotionally intense.
        Keep sentences sharp and punchy.

        Return only the script lines."""

    def build_visual_keyword_prompt(self, topic: "Topic") -> str:
        return f"""Extract 3 to 6 short, concrete, English visual keywords suitable for stock video search.

        Topic:
        {topic.text}

        Rules:
        - English only
        - Nouns or short noun phrases
        - No explanation
        - Comma separated
        - Avoid abstract words
        - Focus on visual elements

        Example:
        brain, aging person, thinking face, time lapse, psychology

        Reply with only comma-separated keywords."""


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
