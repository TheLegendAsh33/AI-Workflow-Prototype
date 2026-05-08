from typing import Any

import httpx
from tenacity import AsyncRetrying, retry_if_exception_type, stop_after_attempt, wait_exponential

from app.core.config import Settings
from app.core.exceptions import ConfigurationError, LLMServiceError, RetryableLLMServiceError
from app.core.logging import get_logger
from app.models.common import PromptBundle
from app.utils.formatting import assistant_response_json_schema

logger = get_logger(__name__)


class LLMGeneratedResponse:
    def __init__(
        self,
        *,
        response_id: str,
        provider: str,
        model: str,
        output_text: str,
        usage: dict[str, Any],
        raw_response: dict[str, Any],
    ) -> None:
        self.response_id = response_id
        self.provider = provider
        self.model = model
        self.output_text = output_text
        self.usage = usage
        self.raw_response = raw_response


class OpenAILLMService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = httpx.AsyncClient(
            base_url=self._settings.openai_base_url.rstrip("/") + "/",
            timeout=httpx.Timeout(self._settings.request_timeout_seconds),
        )

    async def aclose(self) -> None:
        await self._client.aclose()

    async def generate_response(
        self,
        *,
        prompt_bundle: PromptBundle,
        max_output_tokens: int | None,
        request_id: str,
    ) -> LLMGeneratedResponse:
        if not self._settings.is_llm_configured:
            raise ConfigurationError("OPENAI_API_KEY is missing. Add it to your environment or .env file.")

        payload = {
            "model": self._settings.openai_model,
            "instructions": prompt_bundle.system_prompt,
            "input": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": prompt_bundle.user_prompt,
                        }
                    ],
                }
            ],
            "reasoning": {"effort": self._settings.reasoning_effort},
            "text": {
                "format": {
                    "type": "json_schema",
                    "name": "workflow_assistant_response",
                    "schema": assistant_response_json_schema(),
                    "strict": True,
                },
                "verbosity": "medium",
            },
            "max_output_tokens": max_output_tokens or self._settings.default_max_output_tokens,
            "metadata": {
                "application": "ai_workflow_assistant",
                "request_id": request_id,
                "use_case": prompt_bundle.use_case.value,
            },
        }

        response_json = await self._post_with_retry(payload)
        output_text = _extract_output_text(response_json)
        if not output_text:
            raise LLMServiceError("The LLM response did not contain any text output.")

        return LLMGeneratedResponse(
            response_id=response_json.get("id", "unknown"),
            provider="openai",
            model=response_json.get("model", self._settings.openai_model),
            output_text=output_text,
            usage=response_json.get("usage", {}),
            raw_response=response_json,
        )

    async def _post_with_retry(self, payload: dict[str, Any]) -> dict[str, Any]:
        retryer = AsyncRetrying(
            reraise=True,
            stop=stop_after_attempt(self._settings.max_retries),
            wait=wait_exponential(
                multiplier=self._settings.retry_min_seconds,
                min=self._settings.retry_min_seconds,
                max=self._settings.retry_max_seconds,
            ),
            retry=retry_if_exception_type(
                (httpx.TimeoutException, httpx.NetworkError, RetryableLLMServiceError)
            ),
        )

        async for attempt in retryer:
            with attempt:
                logger.info("Calling OpenAI Responses API. attempt=%s", attempt.retry_state.attempt_number)
                return await self._perform_request(payload)

        raise LLMServiceError("Retries exhausted while calling the LLM provider.")

    async def _perform_request(self, payload: dict[str, Any]) -> dict[str, Any]:
        headers = {
            "Authorization": f"Bearer {self._settings.openai_api_key.get_secret_value()}",
            "Content-Type": "application/json",
        }

        response = await self._client.post("responses", headers=headers, json=payload)

        if response.status_code in {408, 409, 429} or response.status_code >= 500:
            raise RetryableLLMServiceError(
                f"OpenAI temporary error {response.status_code}: {response.text[:250]}"
            )

        if response.is_error:
            raise LLMServiceError(
                f"OpenAI request failed with status {response.status_code}: {response.text[:250]}",
                status_code=502,
            )

        return response.json()


def _extract_output_text(response_json: dict[str, Any]) -> str:
    chunks: list[str] = []
    for item in response_json.get("output", []):
        if item.get("type") != "message":
            continue
        for content_item in item.get("content", []):
            if content_item.get("type") in {"output_text", "text"} and content_item.get("text"):
                chunks.append(content_item["text"])
    return "\n".join(chunk.strip() for chunk in chunks if chunk.strip()).strip()
