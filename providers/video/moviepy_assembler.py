import logging
import random
from pathlib import Path
from typing import List

from moviepy import (
    AudioFileClip,
    VideoFileClip,
    TextClip,
    CompositeVideoClip,
    concatenate_videoclips,
    ColorClip,
)

from config import Config
from domain.interfaces import VideoAssemblerProvider
from domain.models import VideoAssemblyRequest, VideoExport


class MoviePyAssemblerProvider(VideoAssemblerProvider):
    def __init__(self, config: Config, logger: logging.Logger | None = None):
        self._config = config
        self._logger = logger or logging.getLogger(__name__)

    def assemble(self, request: VideoAssemblyRequest) -> VideoExport:
        self._logger.info("MoviePy Assembler: Dynamic multi-cut assembly")

        # Slight speed boost for retention
        audio = AudioFileClip(request.audio_path).with_speed_scaled(1.05)
        audio_duration = audio.duration

        lines = self._extract_lines(request.subtitle_path)
        if not lines:
            raise RuntimeError("No script lines found.")

        # Dynamic duration based on text weight
        weights = [max(len(line), 10) for line in lines]
        total_weight = sum(weights)

        durations = [
            audio_duration * (w / total_weight)
            for w in weights
        ]

        clips = []
        used_duration = 0

        for i, line in enumerate(lines):
            segment_duration = max(1.5, durations[i])

            # Prevent overflow
            if used_duration + segment_duration > audio_duration:
                segment_duration = audio_duration - used_duration

            used_duration += segment_duration

            micro_count = 3
            micro_duration = segment_duration / micro_count

            selected_clips = random.sample(
                request.clip_paths,
                k=min(micro_count, len(request.clip_paths)),
            )

            micro_clips = []

            for clip_path in selected_clips:
                base_clip = VideoFileClip(clip_path)

                # Ensure enough length
                if base_clip.duration >= micro_duration:
                    base_clip = base_clip.subclipped(0, micro_duration)
                else:
                    repeats = int(micro_duration // base_clip.duration) + 1
                    base_clip = concatenate_videoclips(
                        [base_clip] * repeats
                    ).subclipped(0, micro_duration)

                # Normalize size
                base_clip = base_clip.resized(height=request.height)

                # Slight zoom variation
                zoom_strength = random.uniform(0.08, 0.14)
                zoomed = base_clip.resized(
                    lambda t: 1 + zoom_strength * (t / micro_duration)
                )

                micro_clips.append(zoomed)

            # --------------------------
            # Manual Crossfade (2.x safe)
            # --------------------------

            crossfade_duration = 0.25
            current_time = 0
            layers = []

            for idx, clip in enumerate(micro_clips):
                if idx == 0:
                    clip = clip.with_start(0)
                    layers.append(clip)
                    current_time += clip.duration
                else:
                    clip = clip.with_start(current_time - crossfade_duration)
                    layers.append(clip)
                    current_time += clip.duration - crossfade_duration

            stitched = CompositeVideoClip(
                layers,
                size=(request.width, request.height)
            ).with_duration(segment_duration)

            # --------------------------
            # Subtitle Layer
            # --------------------------

            font_path = str(
                Path("assets/fonts/NotoSansDevanagari-Bold.ttf").resolve()
            )

            txt = TextClip(
                text=line.upper(),
                font_size=70,
                color="white",
                font=font_path,
                stroke_color="black",
                stroke_width=3,
                method="caption",
                size=(int(request.width * 0.85), None),
            )

            bg = ColorClip(
                size=(txt.w + 40, txt.h + 30),
                color=(0, 0, 0),
            ).with_opacity(0.6).with_duration(segment_duration)

            y_position = int(request.height * 0.72)

            bg = bg.with_position(("center", y_position))
            txt = txt.with_position(("center", y_position)) \
                     .with_duration(segment_duration)

            subtitle = CompositeVideoClip([bg, txt]) \
                .with_duration(segment_duration)

            composite = CompositeVideoClip(
                [stitched, subtitle],
                size=(request.width, request.height),
            ).with_duration(segment_duration)

            clips.append(composite)

        # Final Concatenation
        final_video = concatenate_videoclips(clips, method="compose")
        final_video = final_video.with_audio(audio)

        Path(request.output_path).parent.mkdir(parents=True, exist_ok=True)

        final_video.write_videofile(
            request.output_path,
            fps=30,
            codec="libx264",
            audio_codec="aac",
            threads=4,
        )

        audio.close()
        final_video.close()

        self._logger.info("MoviePy Assembler: Completed dynamic video")

        return VideoExport(
            path=request.output_path,
            width=request.width,
            height=request.height,
            duration_seconds=audio_duration,
        )

    def _extract_lines(self, subtitle_path: str) -> List[str]:
        lines = []
        with open(subtitle_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                if line.isdigit():
                    continue
                if "-->" in line:
                    continue
                lines.append(line)
        return lines
