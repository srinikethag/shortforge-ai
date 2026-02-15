"""Stub subtitle provider: writes minimal SRT file, returns path."""

from pathlib import Path

from domain.interfaces import SubtitleEngineProvider
from domain.models import Script


class StubSubtitleEngineProvider(SubtitleEngineProvider):
    """Writes a minimal .srt file at output_path; returns path."""

    def generate_subtitles(
        self, script: Script, audio_path: str, output_path: str
    ) -> str:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        content = "1\n00:00:00,000 --> 00:00:01,000\n" + (script.content[:50] or "Stub")
        Path(output_path).write_text(content, encoding="utf-8")
        return output_path
