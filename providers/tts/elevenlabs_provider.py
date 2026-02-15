"""Production ElevenLabs TTS provider. API only; config for voice and settings."""

import logging
import time
from pathlib import Path

from config import Config
from domain.interfaces import TTSProvider
from domain.models import AudioAsset


_RETRY_DELAYS = (1, 2, 4)
_REQUEST_TIMEOUT = 30.0
_MAX_RETRIES = 3
_DEFAULT_VOICE = "21m00Tcm4TlvDq8ikWAM"  # ElevenLabs default voice (Rachel)


class ElevenLabsProvider(TTSProvider):
    """
    TTSProvider implementation using ElevenLabs text-to-speech.
    Injects config and optional logger (unit-test friendly).
    """

    def __init__(
        self,
        config: Config,
        logger: logging.Logger | None = None,
    ) -> None:
        self._config = config
        self._logger = logger or logging.getLogger(__name__)

    def _check_api_allowed(self) -> None:
        if not self._config.enable_api_calls:
            raise RuntimeError(
                "API calls are disabled. Set ENABLE_API_CALLS=true or use TTS_PROVIDER=base for stubs."
            )

    def _voice_id_for_language(self, language: str) -> str:
        """Select voice ID from config by language; fallback to default."""
        lang = (language or "").strip().lower()
        raw = None
        if lang == "hindi":
            raw = (self._config.voice_hindi or "").strip()
        elif lang == "kannada":
            raw = (self._config.voice_kannada or "").strip()
        if not raw or raw.lower() == "default":
            return _DEFAULT_VOICE
        return raw

    def _duration_seconds(self, path: str) -> float | None:
        """Return MP3 duration in seconds if detectable; else None."""
        try:
            import mutagen
            audio = mutagen.file(path)
            if audio is not None and hasattr(audio, "info") and audio.info.length is not None:
                return round(audio.info.length, 2)
        except Exception:
            pass
        return None

    def generate_audio(
        self, text: str, language: str, output_path: str
    ) -> AudioAsset:
        self._check_api_allowed()
        if not (self._config.elevenlabs_api_key or "").strip():
            raise RuntimeError("ELEVENLABS_API_KEY is not set.")

        try:
            from elevenlabs.client import ElevenLabs
        except ImportError:
            raise ImportError(
                "ElevenLabs provider requires the elevenlabs package. Install with: pip install elevenlabs"
            ) from None

        voice_id = self._voice_id_for_language(language)
        stability = getattr(self._config, "tts_voice_stability", 0.5)
        similarity = getattr(self._config, "tts_voice_similarity", 0.75)

        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        client = ElevenLabs(
            api_key=self._config.elevenlabs_api_key.strip(),
            timeout=_REQUEST_TIMEOUT,
        )
        last_error: Exception | None = None

        for attempt in range(_MAX_RETRIES):
            try:
                audio_bytes = client.text_to_speech.convert(
                    text=text or " ",
                    voice_id=voice_id,
                    model_id="eleven_multilingual_v2",
                    output_format="mp3_44100_128",
                    voice_settings=dict(
                        stability=stability,
                        similarity_boost=similarity,
                    ),
                )
                if hasattr(audio_bytes, "read"):
                    data = audio_bytes.read()
                elif isinstance(audio_bytes, bytes):
                    data = audio_bytes
                else:
                    data = b"".join(audio_bytes) if audio_bytes else b""
                Path(output_path).write_bytes(data)
                duration = self._duration_seconds(output_path)
                self._logger.info(
                    "generate_audio: success language=%s voice=%s",
                    language,
                    voice_id[:8] if voice_id else "?",
                )
                return AudioAsset(
                    path=output_path,
                    language=language,
                    duration_seconds=duration,
                )
            except Exception as e:
                last_error = e
                self._logger.warning(
                    "ElevenLabs TTS attempt %s/%s failed: %s",
                    attempt + 1,
                    _MAX_RETRIES,
                    e,
                )
                if attempt < _MAX_RETRIES - 1:
                    time.sleep(_RETRY_DELAYS[attempt])

        self._logger.error(
            "ElevenLabs TTS failed after %s retries: %s",
            _MAX_RETRIES,
            last_error,
        )
        raise last_error or RuntimeError("ElevenLabs TTS failed")
