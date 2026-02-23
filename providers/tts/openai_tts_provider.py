"""
OpenAI TTS Provider.
Uses OpenAI audio.speech API for text-to-speech.
"""

import logging
import time
from pathlib import Path
from typing import Optional

from config import Config
from domain.interfaces import TTSProvider
from domain.models import AudioAsset

_RETRY_DELAYS = (1, 2, 4)
_MAX_RETRIES = 3
_REQUEST_TIMEOUT = 30.0


class OpenAITTSProvider(TTSProvider):
    """
    TTSProvider implementation using OpenAI TTS.
    """

    def __init__(
        self,
        config: Config,
        logger: Optional[logging.Logger] = None,
    ) -> None:
        self._config = config
        self._logger = logger or logging.getLogger(__name__)

    def _check_api_allowed(self) -> None:
        if not self._config.enable_api_calls:
            raise RuntimeError(
                "API calls are disabled. Set ENABLE_API_CALLS=true to use OpenAI TTS."
            )

    def _get_duration_seconds(self, file_path: str) -> Optional[float]:
        """
        Try to detect duration using mutagen if available.
        """
        try:
            from mutagen.mp3 import MP3

            audio = MP3(file_path)
            return float(audio.info.length)
        except Exception:
            return None

    def generate_audio(self, text: str, language: str, output_path: str) -> AudioAsset:
        self._check_api_allowed()

        if not self._config.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is not set.")

        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError(
                "OpenAI TTS requires openai package. Install with: pip install openai"
            ) from None

        client = OpenAI(
            api_key=self._config.openai_api_key,
            timeout=_REQUEST_TIMEOUT,
        )

        model = getattr(self._config, "openai_tts_model", "gpt-4o-mini-tts")

        last_error = None

        for attempt in range(_MAX_RETRIES):
            try:
                self._logger.info(
                    "OpenAI TTS: model=%s attempt=%s",
                    model,
                    attempt + 1,
                )

                response = client.audio.speech.create(
                    model=model,
                    voice="alloy",
                    input=text,
                    response_format="mp3",
                )

                # Ensure directory exists
                Path(output_path).parent.mkdir(parents=True, exist_ok=True)

                # Write bytes
                audio_bytes = response.content
                with open(output_path, "wb") as f:
                    f.write(audio_bytes)

                duration = self._get_duration_seconds(output_path)

                self._logger.info("OpenAI TTS: success")

                return AudioAsset(
                    path=output_path,
                    language=language,
                    duration_seconds=duration,
                )

            except Exception as e:
                last_error = e
                self._logger.warning(
                    "OpenAI TTS attempt %s/%s failed: %s",
                    attempt + 1,
                    _MAX_RETRIES,
                    e,
                )

                if attempt < _MAX_RETRIES - 1:
                    time.sleep(_RETRY_DELAYS[attempt])

        self._logger.error("OpenAI TTS failed after retries: %s", last_error)
        raise last_error or RuntimeError("OpenAI TTS failed")
