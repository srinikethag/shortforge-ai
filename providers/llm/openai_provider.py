"""Production OpenAI LLM provider. API only; prompts from PromptFactory."""

import logging
import time
import uuid
from app.prompts.prompt_factory import PromptFactory
from config import Config
from domain.interfaces import LLMProvider
from domain.models import Script, Topic


# Backoff delays in seconds for retries (1s, 2s, 4s)
_RETRY_DELAYS = (1, 2, 4)
_REQUEST_TIMEOUT = 30.0
_MAX_RETRIES = 3


def _trim_response(text: str) -> str:
    """Strip whitespace and remove leading/trailing quotes if present."""
    text = (text or "").strip()
    for q in ('"', "'", "`"):
        if text.startswith(q) and text.endswith(q) and len(text) >= 2:
            text = text[1:-1].strip()
    return text


class OpenAIProvider(LLMProvider):
    """
    LLMProvider implementation using OpenAI Chat Completions.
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
                "API calls are disabled. Set ENABLE_API_CALLS=true or use LLM_PROVIDER=base for stubs."
            )

    def _call_completion(self, prompt: str) -> str:
        """Call OpenAI chat completion with retries and timeout. Returns content string."""
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError("OpenAI provider requires the openai package. Install with: pip install openai") from None

        if not self._config.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is not set.")

        client = OpenAI(
            api_key=self._config.openai_api_key,
            timeout=_REQUEST_TIMEOUT,
        )
        last_error: Exception | None = None

        for attempt in range(_MAX_RETRIES):
            try:
                resp = client.chat.completions.create(
                    model=self._config.openai_model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=self._config.openai_temperature,
                    max_tokens=self._config.openai_max_tokens,
                )
                choice = resp.choices[0] if resp.choices else None
                if not choice or not getattr(choice, "message", None):
                    raise RuntimeError("Empty or invalid response from OpenAI")
                content = (choice.message.content or "").strip()
                return content
            except Exception as e:
                last_error = e
                self._logger.warning(
                    "OpenAI call attempt %s/%s failed: %s",
                    attempt + 1,
                    _MAX_RETRIES,
                    e,
                )
                if attempt < _MAX_RETRIES - 1:
                    delay = _RETRY_DELAYS[attempt]
                    time.sleep(delay)

        self._logger.error("OpenAI call failed after %s retries: %s", _MAX_RETRIES, last_error)
        raise last_error or RuntimeError("OpenAI call failed")

    def generate_topic(self, language: str) -> Topic:
        self._check_api_allowed()
        version = self._config.script_prompt_version
        builder = PromptFactory.get(version)
        prompt = builder.build_topic_prompt(language)

        self._logger.info(
            "generate_topic: model=%s prompt_version=%s max_tokens=%s",
            self._config.openai_model,
            version,
            self._config.openai_max_tokens,
        )
        try:
            content = self._call_completion(prompt)
            text = _trim_response(content)
            topic = Topic(
                id=str(uuid.uuid4()),
                text=text or "Untitled topic",
                language=language,
            )
            self._logger.info("generate_topic: success topic_id=%s", topic.id)
            return topic
        except Exception as e:
            self._logger.exception("generate_topic: failure")
            raise

    def generate_script(self, topic: Topic, language: str) -> Script:
        self._check_api_allowed()
        version = self._config.script_prompt_version
        builder = PromptFactory.get(version)
        target_duration = getattr(self._config, "script_target_duration", 45)
        prompt = builder.build_script_prompt(topic, language, target_duration)

        self._logger.info(
            "generate_script: model=%s prompt_version=%s max_tokens=%s",
            self._config.openai_model,
            version,
            self._config.openai_max_tokens,
        )
        try:
            content = self._call_completion(prompt)
            text = _trim_response(content)
            script = Script(
                content=text or "",
                language=language,
                segment_count=None,
            )
            self._logger.info("generate_script: success")
            return script
        except Exception as e:
            self._logger.exception("generate_script: failure")
            raise

    def generate_visual_keywords(self, topic: Topic) -> str:
        self._check_api_allowed()
        version = self._config.script_prompt_version
        builder = PromptFactory.get(version)
        prompt = builder.build_visual_keyword_prompt(topic)

        self._logger.info("generate_visual_keywords: model=%s", self._config.openai_model)

        content = self._call_completion(prompt)
        return _trim_response(content)