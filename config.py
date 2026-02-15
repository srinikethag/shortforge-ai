"""Configuration from environment. No global mutable state. Future SaaS-ready."""

import os
from dataclasses import dataclass


def parse_bool(value: str) -> bool:
    """Parse string to bool. True for 1, true, yes, on; False otherwise."""
    if value is None:
        return False
    return str(value).strip().lower() in ("1", "true", "yes", "on")


def parse_list(value: str, separator: str = ",") -> list[str]:
    """Parse comma-separated string to list of stripped, non-empty strings."""
    if not value or not str(value).strip():
        return []
    return [s.strip() for s in str(value).split(separator) if s.strip()]


@dataclass
class Config:
    """Application configuration. All values from env with sensible defaults."""

    # Provider selection (registry key; default: base = stub)
    llm_provider: str
    tts_provider: str
    translation_provider: str
    stock_provider: str
    video_assembler_provider: str
    subtitle_engine_provider: str

    # Paths
    output_dir: str
    temp_dir: str
    log_dir: str
    enable_file_logging: bool

    # Video
    video_width: int
    video_height: int
    video_max_duration: int
    stock_clip_count: int

    # Language (primary = languages[0])
    languages: list[str]
    voice_hindi: str
    voice_kannada: str

    # OpenAI
    openai_api_key: str
    openai_model: str
    openai_temperature: float
    openai_max_tokens: int
    script_prompt_version: str
    script_target_duration: int  # seconds, for script prompt

    # Translation
    google_translate_api_key: str
    deepl_api_key: str

    # TTS
    elevenlabs_api_key: str
    tts_voice_stability: float
    tts_voice_similarity: float

    # Stock
    pexels_api_key: str
    stock_video_orientation: str

    # Safety
    max_videos_per_run: int
    enable_api_calls: bool


def _env(key: str, default: str = "") -> str:
    return os.environ.get(key, default).strip()


def _env_int(key: str, default: int) -> int:
    try:
        return int(os.environ.get(key, str(default)).strip())
    except ValueError:
        return default


def _env_float(key: str, default: float) -> float:
    try:
        return float(os.environ.get(key, str(default)).strip())
    except ValueError:
        return default


def get_config(
    *,
    output_dir: str | None = None,
    temp_dir: str | None = None,
    languages: list[str] | None = None,
) -> Config:
    """
    Build Config from os.environ. Override with kwargs where provided.
    Primary language = languages[0]. Strips and lowercases languages.
    """
    raw_languages = _env("LANGUAGES", "hindi,kannada")
    lang_list = [s.strip().lower() for s in parse_list(raw_languages) if s]
    if not lang_list:
        lang_list = ["hindi", "kannada"]

    return Config(
        # Provider selection
        llm_provider=_env("LLM_PROVIDER", "base").lower(),
        tts_provider=_env("TTS_PROVIDER", "base").lower(),
        translation_provider=_env("TRANSLATION_PROVIDER", "base").lower(),
        stock_provider=_env("STOCK_PROVIDER", "base").lower(),
        video_assembler_provider=_env("VIDEO_ASSEMBLER_PROVIDER", "base").lower(),
        subtitle_engine_provider=_env("SUBTITLE_ENGINE_PROVIDER", "base").lower(),
        # Paths
        output_dir=output_dir or _env("OUTPUT_DIR", "data/output"),
        temp_dir=temp_dir or _env("TEMP_DIR", "data/temp"),
        log_dir=_env("LOG_DIR", "data/logs"),
        enable_file_logging=parse_bool(os.environ.get("ENABLE_FILE_LOGGING", "true")),
        # Video
        video_width=_env_int("VIDEO_WIDTH", 1080),
        video_height=_env_int("VIDEO_HEIGHT", 1920),
        video_max_duration=_env_int("VIDEO_MAX_DURATION", 60),
        stock_clip_count=_env_int("STOCK_CLIP_COUNT", 5),
        # Language
        languages=languages or lang_list,
        voice_hindi=_env("VOICE_HINDI", "default"),
        voice_kannada=_env("VOICE_KANNADA", "default"),
        # OpenAI
        openai_api_key=_env("OPENAI_API_KEY"),
        openai_model=_env("OPENAI_MODEL", "gpt-4o-mini"),
        openai_temperature=_env_float("OPENAI_TEMPERATURE", 0.7),
        openai_max_tokens=_env_int("OPENAI_MAX_TOKENS", 2048),
        script_prompt_version=_env("SCRIPT_PROMPT_VERSION", "v1").lower(),
        script_target_duration=_env_int("SCRIPT_TARGET_DURATION", 45),
        # Translation
        google_translate_api_key=_env("GOOGLE_TRANSLATE_API_KEY"),
        deepl_api_key=_env("DEEPL_API_KEY"),
        # TTS
        elevenlabs_api_key=_env("ELEVENLABS_API_KEY"),
        tts_voice_stability=_env_float("TTS_VOICE_STABILITY", 0.5),
        tts_voice_similarity=_env_float("TTS_VOICE_SIMILARITY", 0.75),
        # Stock
        pexels_api_key=_env("PEXELS_API_KEY"),
        stock_video_orientation=_env("STOCK_VIDEO_ORIENTATION", "portrait").lower(),
        # Safety
        max_videos_per_run=_env_int("MAX_VIDEOS_PER_RUN", 10),
        enable_api_calls=parse_bool(os.environ.get("ENABLE_API_CALLS", "true")),
    )


def print_config_summary(config: Config) -> None:
    """Print a clean config summary at startup. No API keys."""
    lines = [
        "--- Config summary ---",
        f"Providers: llm={config.llm_provider}, tts={config.tts_provider}, translation={config.translation_provider}, stock={config.stock_provider}, video_assembler={config.video_assembler_provider}, subtitle={config.subtitle_engine_provider}",
        f"Languages: {config.languages} (primary={config.languages[0] if config.languages else 'none'})",
        f"Video: {config.video_width}x{config.video_height}, max_duration={config.video_max_duration}s, stock_clips={config.stock_clip_count}",
        f"Output dir: {config.output_dir}",
        f"Log dir: {config.log_dir}, file_logging={config.enable_file_logging}",
        f"Safety: max_videos_per_run={config.max_videos_per_run}, enable_api_calls={config.enable_api_calls}",
        "----------------------",
    ]
    print("\n".join(lines), flush=True)
