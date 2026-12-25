"""Fixed endpoint configuration and model capability metadata for UncensoredLabs."""

from __future__ import annotations

from typing import Any

API_BASE_URL = "https://uncensoredlabs.dev/v1"
MODELS_ENDPOINT = "https://uncensoredlabs.dev/v1/models"
PLUGIN_VERSION = "0.1.1"
USER_AGENT = f"dify-uncensoredlabs-plugin/{PLUGIN_VERSION}"
VALIDATION_TIMEOUT_SECONDS = 15

# Supported reasoning_effort levels per predefined model ID, matching /v1/models.
MODEL_REASONING_EFFORTS: dict[str, tuple[str, ...]] = {
    "qwen4-35b-a3b-abliterated": ("none", "low", "high", "max"),
    "mistral-5-nano-abliterated": ("low", "high", "max"),
    "deepseek-v4.1-flash-1214-abliterated": ("none", "low", "high", "max"),
    "deepseek-v4.1-flash-1214": ("none", "low", "high", "max"),
    "glm-5.4-abliterated": ("low", "high", "max"),
    "glm-5.3-flash-abliterated": ("low", "high", "max"),
    "glm-5.3-abliterated": ("low", "high", "max"),
    "kimi-k3.1-pro-abliterated": ("low", "high", "max"),
    "kimi-k3.1-pro": ("low", "high", "max"),
    "minimax-m3.1-flash": ("low", "high", "max"),
}


def build_runtime_config(raw_config: dict[str, Any]) -> dict[str, Any]:
    """Return a copy of provider settings pinned strictly to uncensoredlabs.dev.

    Any injected endpoint_url is overwritten so keys are only ever sent over
    HTTPS to the fixed UncensoredLabs API host.
    """
    runtime_config = dict(raw_config)
    runtime_config["endpoint_url"] = API_BASE_URL
    runtime_config["mode"] = "chat"
    runtime_config["function_calling_type"] = "tool_call"
    runtime_config["stream_function_calling"] = "supported"
    runtime_config["validate_credentials_max_tokens"] = 64

    existing_headers = runtime_config.get("extra_headers")
    headers = dict(existing_headers) if isinstance(existing_headers, dict) else {}
    headers["User-Agent"] = USER_AGENT
    runtime_config["extra_headers"] = headers
    return runtime_config


def normalize_model_parameters(
    model: str, model_parameters: dict[str, Any]
) -> dict[str, Any]:
    """Validate and normalize UncensoredLabs-specific generation parameters."""
    params = dict(model_parameters)
    effort = params.get("reasoning_effort")
    if effort is None or effort == "":
        params.pop("reasoning_effort", None)
        return params

    if isinstance(effort, str):
        normalized = effort.strip().lower()
        base_model = model.removesuffix(":free")
        allowed = MODEL_REASONING_EFFORTS.get(base_model)
        if allowed is not None and normalized not in allowed:
            params.pop("reasoning_effort", None)
        else:
            params["reasoning_effort"] = normalized
    else:
        params.pop("reasoning_effort", None)
    return params
