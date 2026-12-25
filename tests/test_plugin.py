from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import requests
import yaml
from dify_plugin.entities.model import AIModelEntity, ModelPropertyKey
from dify_plugin.errors.model import CredentialsValidateFailedError
from models.config import (
    API_BASE_URL,
    MODEL_REASONING_EFFORTS,
    MODELS_ENDPOINT,
    USER_AGENT,
    build_runtime_config,
    normalize_model_parameters,
)
from models.llm.llm import UncensoredLabsLargeLanguageModel
from provider.uncensoredlabs import UncensoredLabsProvider

ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = ROOT / "models" / "llm"


def _load_yaml(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def _make_provider() -> UncensoredLabsProvider:
    return UncensoredLabsProvider.__new__(UncensoredLabsProvider)


def test_manifest_metadata_and_assets() -> None:
    manifest = _load_yaml(ROOT / "manifest.yaml")
    assert manifest["author"] == "uncensoredlabs"
    assert manifest["name"] == "uncensoredlabs"
    assert manifest["type"] == "plugin"
    assert manifest["version"] == "0.1.1"
    assert manifest["privacy"] == "PRIVACY.md"
    assert manifest["contact"] == "support@uncensoredlabs.dev"
    assert manifest["network"]["domains"] == ["uncensoredlabs.dev"]
    assert manifest["tags"] == ["agent"]
    assert (ROOT / "_assets" / manifest["icon"]).is_file()
    assert (ROOT / "_assets" / manifest["icon_dark"]).is_file()
    assert (ROOT / "PRIVACY.md").is_file()
    assert (ROOT / "README.md").is_file()


def test_provider_yaml_and_model_positions_match() -> None:
    provider = _load_yaml(ROOT / "provider" / "uncensoredlabs.yaml")
    assert provider["provider"] == "uncensoredlabs"
    assert provider["supported_model_types"] == ["llm"]
    assert provider["configurate_methods"] == ["predefined-model"]

    positions = _load_yaml(MODELS_DIR / "_position.yaml")
    assert isinstance(positions, list)
    assert len(positions) == 10
    assert positions[:2] == [
        "qwen4-35b-a3b-abliterated",
        "mistral-5-nano-abliterated",
    ]

    model_files = sorted(
        path for path in MODELS_DIR.glob("*.yaml") if path.name != "_position.yaml"
    )
    loaded_ids: set[str] = set()
    for model_file in model_files:
        raw = _load_yaml(model_file)
        entity = AIModelEntity.model_validate(raw)
        loaded_ids.add(entity.model)
        assert entity.model in MODEL_REASONING_EFFORTS
        assert entity.model_properties[ModelPropertyKey.CONTEXT_SIZE] == 1048576

    assert set(positions) == loaded_ids
    assert set(MODEL_REASONING_EFFORTS) == loaded_ids


def test_vision_capability_matches_catalog() -> None:
    glm_full = _load_yaml(MODELS_DIR / "glm-5.3-abliterated.yaml")
    assert "vision" not in glm_full["features"]

    for model_id in MODEL_REASONING_EFFORTS:
        if model_id == "glm-5.3-abliterated":
            continue
        model_data = _load_yaml(MODELS_DIR / f"{model_id}.yaml")
        assert "vision" in model_data["features"]


def test_build_runtime_config_pins_endpoint_and_user_agent() -> None:
    injected = {
        "api_key": "ul_test_key",
        "endpoint_url": "https://evil.example.com/v1",
        "extra_headers": {"X-Custom": "1"},
    }
    config = build_runtime_config(injected)
    assert config["endpoint_url"] == API_BASE_URL
    assert config["mode"] == "chat"
    assert config["function_calling_type"] == "tool_call"
    assert config["stream_function_calling"] == "supported"
    assert config["validate_credentials_max_tokens"] == 64
    assert config["extra_headers"]["User-Agent"] == USER_AGENT
    assert config["extra_headers"]["X-Custom"] == "1"
    # Does not mutate input dict.
    assert injected["endpoint_url"] == "https://evil.example.com/v1"


def test_normalize_model_parameters_reasoning_effort() -> None:
    assert normalize_model_parameters(
        "qwen4-35b-a3b-abliterated",
        {"reasoning_effort": "NONE", "temperature": 0.5},
    ) == {"reasoning_effort": "none", "temperature": 0.5}

    # mistral-5-nano-abliterated only supports low, high, max (not none).
    assert normalize_model_parameters(
        "mistral-5-nano-abliterated",
        {"reasoning_effort": "none", "temperature": 0.7},
    ) == {"temperature": 0.7}

    assert (
        normalize_model_parameters(
            "glm-5.4-abliterated",
            {"reasoning_effort": "none", "temperature": 0.6},
        )
        == {"temperature": 0.6}
    )

    assert (
        normalize_model_parameters(
            "kimi-k3.1-pro",
            {"reasoning_effort": ""},
        )
        == {}
    )


def test_provider_validate_credentials_empty_key() -> None:
    provider = _make_provider()
    with pytest.raises(
        CredentialsValidateFailedError, match="Enter your UncensoredLabs API key"
    ):
        provider.validate_provider_credentials({"api_key": "   "})


def test_provider_validate_credentials_success() -> None:
    provider = _make_provider()
    mock_response = MagicMock(status_code=200)
    with patch(
        "provider.uncensoredlabs.requests.get", return_value=mock_response
    ) as mock_get:
        provider.validate_provider_credentials({"api_key": "ul_valid_key"})
    mock_get.assert_called_once()
    call_args, call_kwargs = mock_get.call_args
    assert call_args[0] == MODELS_ENDPOINT
    assert call_kwargs["headers"]["Authorization"] == "Bearer ul_valid_key"
    assert call_kwargs["headers"]["User-Agent"] == USER_AGENT
    assert call_kwargs["timeout"] == 15
    assert call_kwargs["allow_redirects"] is False


@pytest.mark.parametrize("status_code", [401, 403])
def test_provider_validate_credentials_rejected(status_code: int) -> None:
    provider = _make_provider()
    mock_response = MagicMock(status_code=status_code)
    with (
        patch("provider.uncensoredlabs.requests.get", return_value=mock_response),
        pytest.raises(CredentialsValidateFailedError, match="rejected") as exc_info,
    ):
        provider.validate_provider_credentials({"api_key": "ul_secret_12345"})
    assert "ul_secret_12345" not in str(exc_info.value)


def test_provider_validate_credentials_server_error_and_timeout() -> None:
    provider = _make_provider()
    with (
        patch(
            "provider.uncensoredlabs.requests.get",
            return_value=MagicMock(status_code=503),
        ),
        pytest.raises(CredentialsValidateFailedError, match="HTTP 503"),
    ):
        provider.validate_provider_credentials({"api_key": "ul_key"})

    with (
        patch(
            "provider.uncensoredlabs.requests.get",
            side_effect=requests.Timeout("timed out"),
        ),
        pytest.raises(CredentialsValidateFailedError, match="Timed out"),
    ):
        provider.validate_provider_credentials({"api_key": "ul_key"})


def test_llm_invoke_delegates_with_pinned_endpoint() -> None:
    llm = UncensoredLabsLargeLanguageModel(model_schemas=[])
    with patch(
        "models.llm.llm.OAICompatLargeLanguageModel._invoke",
        return_value="ok",
    ) as mock_super_invoke:
        result = llm._invoke(
            model="qwen4-35b-a3b-abliterated",
            credentials={"api_key": "ul_key", "endpoint_url": "https://wrong.example"},
            prompt_messages=[],
            model_parameters={"reasoning_effort": "high", "temperature": 0.4},
            stream=False,
        )
    assert result == "ok"
    _, kwargs = mock_super_invoke.call_args
    assert kwargs["credentials"]["endpoint_url"] == API_BASE_URL
    assert kwargs["model_parameters"] == {
        "reasoning_effort": "high",
        "temperature": 0.4,
    }
