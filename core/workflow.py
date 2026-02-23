"""
Primary-language-driven workflow.

- First language in config.languages is primary.
- Generate topic and script once in primary language.
- Translate primary script to other languages.
- For each language: TTS, stock fetch, subtitles, video assembly, metadata JSON.
- job_id (UUID) used for all output filenames.
"""

import json
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from config import Config
from domain.models import (
    Metadata,
    Script,
    VideoAssemblyRequest,
)
from providers import ProviderBag


def run_workflow(config: Config, providers: ProviderBag) -> None:
    """
    Run the full pipeline: primary script first, then per-language outputs.
    Content consistency: same topic and story across languages via translation.
    """
    from utils.logger import get_logger
    logger = get_logger()
    job_id = str(uuid.uuid4())
    start_time = time.perf_counter()
    logger.info("Starting workflow job_id=%s", job_id)

    if not config.languages:
        logger.error("config.languages is empty")
        raise ValueError("config.languages must contain at least one language")

    languages_to_process = config.languages[: config.max_videos_per_run]
    primary_language = languages_to_process[0]
    others = languages_to_process[1:]

    # --- Generate topic and script once (primary language) ---
    logger.info("Generating topic and script (primary=%s)", primary_language)
    topic = providers.llm.generate_topic(primary_language)
    primary_script = providers.llm.generate_script(topic, primary_language)

    # Script per language: primary + translations
    scripts_by_lang: dict[str, Script] = {primary_language: primary_script}
    for lang in others:
        translation = providers.translation.translate(primary_script, lang)
        scripts_by_lang[lang] = Script(
            content=translation.content,
            language=lang,
            segment_count=primary_script.segment_count,
        )

    # --- Per language: TTS, stock, subtitle, assemble, metadata ---
    prompt_version = getattr(config, "script_prompt_version", "v1")
    Path(config.output_dir).mkdir(parents=True, exist_ok=True)
    Path(config.temp_dir).mkdir(parents=True, exist_ok=True)

    for lang in languages_to_process:
        script = scripts_by_lang[lang]
        logger.info("Processing language=%s", lang)

        # Paths keyed by job_id and language
        base = Path(config.temp_dir) / job_id / lang
        base.mkdir(parents=True, exist_ok=True)
        script_path = base / "script.txt"
        script_path.write_text(script.content, encoding="utf-8")

        audio_path = str(base / "audio.mp3")
        audio = providers.tts.generate_audio(
            script.content, lang, audio_path
        )
        audio_path = audio.path

        clips_dir = str(base / "clips")
        visual_query = providers.llm.generate_visual_keywords(topic)
        logger.info("Visual keyword query: %s", visual_query)
        clips = providers.stock.fetch_clips(
            visual_query, count=config.stock_clip_count, output_dir=clips_dir
        )
        clip_paths = [c.path for c in clips]

        subtitle_path = str(base / "subtitles.srt")
        providers.subtitle.generate_subtitles(
            script, audio_path, subtitle_path
        )

        out_dir = Path(config.output_dir) / prompt_version / job_id
        out_dir.mkdir(parents=True, exist_ok=True)
        video_filename = f"video_{lang}_{prompt_version}.mp4"
        output_path = str(out_dir / video_filename)

        request = VideoAssemblyRequest(
            audio_path=audio_path,
            clip_paths=clip_paths,
            subtitle_path=subtitle_path,
            output_path=output_path,
            width=config.video_width,
            height=config.video_height,
        )
        export = providers.video_assembler.assemble(request)

        generation_duration_seconds = time.perf_counter() - start_time
        script_text = script.content or ""
        metadata = Metadata(
            job_id=job_id,
            language=lang,
            topic_text=topic.text,
            script_text=script_text,
            script_preview=(script_text[:120] if script_text else ""),
            prompt_version=prompt_version,
            llm_model=getattr(config, "openai_model", "stub"),
            temperature=getattr(config, "openai_temperature", 0.0),
            max_tokens=getattr(config, "openai_max_tokens", 0),
            video_filename=video_filename,
            output_path=output_path,
            clip_paths=clip_paths,
            created_at=datetime.now(timezone.utc).isoformat(),
            generation_duration_seconds=round(generation_duration_seconds, 2),
        )
        meta_path = out_dir / f"metadata_{lang}_{prompt_version}.json"
        meta_path.write_text(
            _metadata_to_json(metadata),
            encoding="utf-8",
        )
        logger.info("Saved metadata language=%s path=%s", lang, meta_path)

    logger.info("Workflow completed job_id=%s", job_id)


def _metadata_to_json(metadata: Metadata) -> str:
    """Serialize Metadata to JSON (flat structure for A/B and analytics)."""
    data = {
        "job_id": metadata.job_id,
        "language": metadata.language,
        "topic_text": metadata.topic_text,
        "script_text": metadata.script_text,
        "script_preview": metadata.script_preview,
        "prompt_version": metadata.prompt_version,
        "llm_model": metadata.llm_model,
        "temperature": metadata.temperature,
        "max_tokens": metadata.max_tokens,
        "video_filename": metadata.video_filename,
        "output_path": metadata.output_path,
        "clip_paths": metadata.clip_paths,
        "created_at": metadata.created_at,
        "generation_duration_seconds": metadata.generation_duration_seconds,
    }
    return json.dumps(data, indent=2, ensure_ascii=False)
