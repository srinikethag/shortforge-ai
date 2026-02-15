"""Domain models for the short video generation engine. No I/O."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Language(str, Enum):
    """Supported languages."""

    HINDI = "hindi"
    KANNADA = "kannada"


@dataclass
class Topic:
    """Generated topic for a short video."""

    id: str
    text: str
    language: str


@dataclass
class Script:
    """Storytelling script (primary or translated)."""

    content: str
    language: str
    segment_count: Optional[int] = None


@dataclass
class Translation:
    """Translated script content."""

    content: str
    source_language: str
    target_language: str


@dataclass
class AudioAsset:
    """TTS-generated audio file."""

    path: str
    language: str
    duration_seconds: Optional[float] = None


@dataclass
class StockClip:
    """Fetched stock video clip."""

    path: str
    duration_seconds: float
    source_url: Optional[str] = None


@dataclass
class VideoAssemblyRequest:
    """Structured request for video assembly. Prevents signature explosion."""

    audio_path: str
    clip_paths: list[str]
    subtitle_path: str
    output_path: str
    width: int
    height: int


@dataclass
class VideoExport:
    """Assembled video output."""

    path: str
    width: int
    height: int
    duration_seconds: Optional[float] = None


@dataclass
class Metadata:
    """Metadata saved alongside each video export (JSON). A/B and analytics."""

    job_id: str
    language: str
    topic_text: str
    script_text: str
    script_preview: str  # first 120 characters
    prompt_version: str
    llm_model: str
    temperature: float
    max_tokens: int
    video_filename: str
    output_path: str
    clip_paths: list[str] = field(default_factory=list)
    created_at: str = ""  # ISO 8601
    generation_duration_seconds: float = 0.0
