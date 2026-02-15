"""Stub TTS provider: writes empty/minimal file, returns AudioAsset."""

from pathlib import Path

from domain.interfaces import TTSProvider
from domain.models import AudioAsset


class StubTTSProvider(TTSProvider):
    """Writes a minimal placeholder file at output_path."""

    def __init__(self, config=None) -> None:
        """Accept config for registry compatibility; ignored."""
        self._config = config

    def generate_audio(
        self, text: str, language: str, output_path: str
    ) -> AudioAsset:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        Path(output_path).write_text("", encoding="utf-8")
        return AudioAsset(path=output_path, language=language, duration_seconds=1.0)
