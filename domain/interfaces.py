"""Abstract provider interfaces. Strategy pattern; no I/O in interfaces."""

from abc import ABC, abstractmethod

from domain.models import (
    AudioAsset,
    Script,
    StockClip,
    Topic,
    Translation,
    VideoAssemblyRequest,
    VideoExport,
)


class LLMProvider(ABC):
    """Topic and script generation. Topic generated only once in primary language."""

    @abstractmethod
    def generate_topic(self, language: str) -> Topic:
        """Generate a topic for a short video in the given language."""
        ...

    @abstractmethod
    def generate_script(self, topic: Topic, language: str) -> Script:
        """Generate storytelling script from topic in the given language."""
        ...
    
    @abstractmethod
    def generate_visual_keywords(self, topic: Topic) -> str:
        """Generate 3-6 short English keywords suitable for stock video search."""
        ...


class TranslationProvider(ABC):
    """Translate script to another language. Kept separate for Google/DeepL/local swap."""

    @abstractmethod
    def translate(self, script: Script, target_language: str) -> Translation:
        """Translate script content to target language."""
        ...


class TTSProvider(ABC):
    """Text-to-speech audio generation."""

    @abstractmethod
    def generate_audio(
        self, text: str, language: str, output_path: str
    ) -> AudioAsset:
        """Generate TTS audio; write to output_path. Return asset metadata."""
        ...


class StockVideoProvider(ABC):
    """Fetch stock video clips."""

    @abstractmethod
    def fetch_clips(
        self, query: str, count: int, output_dir: str
    ) -> list[StockClip]:
        """Fetch count clips for query; save to output_dir. Return clip metadata."""
        ...


class SubtitleEngineProvider(ABC):
    """Generate subtitle file from script and audio. Swappable (Whisper, word-level, etc.)."""

    @abstractmethod
    def generate_subtitles(
        self, script: Script, audio_path: str, output_path: str
    ) -> str:
        """Generate subtitle file; write to output_path. Return path to subtitle file."""
        ...


class VideoAssemblerProvider(ABC):
    """Assemble final video from audio, clips, and subtitles. No subtitle logic inside."""

    @abstractmethod
    def assemble(self, request: VideoAssemblyRequest) -> VideoExport:
        """Assemble video from request. Overlay subtitles from request.subtitle_path."""
        ...
