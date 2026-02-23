"""Provider registry and ProviderBag. Config-driven selection."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from config import Config
from providers.llm.base import StubLLMProvider
from providers.llm.openai_provider import OpenAIProvider
from providers.stock.base import StubStockVideoProvider
from providers.subtitle.base import StubSubtitleEngineProvider
from providers.translation.base import StubTranslationProvider
from providers.tts.base import StubTTSProvider
from providers.tts.elevenlabs_provider import ElevenLabsProvider
from providers.video.base import StubVideoAssemblerProvider
from providers.tts.openai_tts_provider import OpenAITTSProvider
from providers.video.moviepy_assembler import MoviePyAssemblerProvider
from providers.stock.pexels_provider import PexelsStockProvider


if TYPE_CHECKING:
    from domain.interfaces import (
        LLMProvider,
        StockVideoProvider,
        SubtitleEngineProvider,
        TranslationProvider,
        TTSProvider,
        VideoAssemblerProvider,
    )

# Registry: provider name (from env) -> implementation class
LLM_REGISTRY: dict[str, type] = {"base": StubLLMProvider, "openai": OpenAIProvider}
TTS_REGISTRY: dict[str, type] = {"base": StubTTSProvider, "elevenlabs": ElevenLabsProvider, "openai": OpenAITTSProvider}
TRANSLATION_REGISTRY: dict[str, type] = {"base": StubTranslationProvider}
STOCK_REGISTRY: dict[str, type] = {"base": StubStockVideoProvider, "pexels": PexelsStockProvider}
SUBTITLE_REGISTRY: dict[str, type] = {"base": StubSubtitleEngineProvider}
VIDEO_ASSEMBLER_REGISTRY: dict[str, type] = {"base": StubVideoAssemblerProvider, "moviepy": MoviePyAssemblerProvider}


@dataclass
class ProviderBag:
    """All providers injected for the workflow. No TopicProvider."""

    llm: "LLMProvider"
    translation: "TranslationProvider"
    tts: "TTSProvider"
    stock: "StockVideoProvider"
    subtitle: "SubtitleEngineProvider"
    video_assembler: "VideoAssemblerProvider"


def build_providers(config: Config) -> ProviderBag:
    """Build ProviderBag from config (registry lookup). Manual DI."""
    llm_cls = LLM_REGISTRY.get(config.llm_provider) or StubLLMProvider
    tts_cls = TTS_REGISTRY.get(config.tts_provider) or StubTTSProvider
    trans_cls = TRANSLATION_REGISTRY.get(config.translation_provider) or StubTranslationProvider
    stock_cls = STOCK_REGISTRY.get(config.stock_provider) or StubStockVideoProvider
    sub_cls = SUBTITLE_REGISTRY.get(config.subtitle_engine_provider) or StubSubtitleEngineProvider
    vid_cls = VIDEO_ASSEMBLER_REGISTRY.get(config.video_assembler_provider) or StubVideoAssemblerProvider

    return ProviderBag(
        llm=llm_cls(config),
        translation=trans_cls(),
        tts=tts_cls(config),
        stock=stock_cls(config),
        subtitle=sub_cls(),
        video_assembler=vid_cls(config),
    )
