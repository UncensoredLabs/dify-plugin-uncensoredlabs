from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import OAICompatLargeLanguageModel
from dify_plugin.entities.model.llm import LLMResult
from dify_plugin.entities.model.message import PromptMessage, PromptMessageTool

from models.config import build_runtime_config, normalize_model_parameters


class UncensoredLabsLargeLanguageModel(OAICompatLargeLanguageModel):
    """UncensoredLabs chat models over the OpenAI-compatible /v1/chat/completions API."""

    def _invoke(
        self,
        model: str,
        credentials: dict[str, Any],
        prompt_messages: list[PromptMessage],
        model_parameters: dict[str, Any],
        tools: list[PromptMessageTool] | None = None,
        stop: list[str] | None = None,
        stream: bool = True,
        user: str | None = None,
    ) -> LLMResult | Generator:
        runtime_config = build_runtime_config(credentials)
        normalized_params = normalize_model_parameters(model, model_parameters)
        return super()._invoke(
            model=model,
            credentials=runtime_config,
            prompt_messages=prompt_messages,
            model_parameters=normalized_params,
            tools=tools,
            stop=stop,
            stream=stream,
            user=user,
        )

    def validate_credentials(self, model: str, credentials: dict[str, Any]) -> None:
        runtime_config = build_runtime_config(credentials)
        super().validate_credentials(model, runtime_config)
