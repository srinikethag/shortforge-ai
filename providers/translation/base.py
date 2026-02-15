"""Stub translation provider: returns script content as-is with target language."""

from domain.interfaces import TranslationProvider
from domain.models import Script, Translation


class StubTranslationProvider(TranslationProvider):
    """Returns a Translation with same content, target_language set."""

    def translate(self, script: Script, target_language: str) -> Translation:
        return Translation(
            content=script.content,
            source_language=script.language,
            target_language=target_language,
        )
