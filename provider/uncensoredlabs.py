from __future__ import annotations

import requests
from dify_plugin import ModelProvider
from dify_plugin.errors.model import CredentialsValidateFailedError
from models.config import (
    USER_AGENT,
    VALIDATION_TIMEOUT_SECONDS,
)


class UncensoredLabsProvider(ModelProvider):
    """Model provider for the UncensoredLabs OpenAI-compatible inference API."""

    def validate_provider_credentials(self, credentials: dict) -> None:
        raw_value = credentials.get("api_key")
        bearer = raw_value.strip() if isinstance(raw_value, str) else ""
        if not bearer:
            raise CredentialsValidateFailedError("Enter your UncensoredLabs API key.")

        # GET /v1/models verifies Bearer authentication without spending tokens:
        # valid keys return HTTP 200; invalid keys return HTTP 401.
        try:
            response = requests.get(
                "https://uncensoredlabs.dev/v1/models",
                headers={
                    "Authorization": f"Bearer {bearer}",
                    "User-Agent": USER_AGENT,
                },
                timeout=VALIDATION_TIMEOUT_SECONDS,
                allow_redirects=False,
            )
        except requests.Timeout:
            raise CredentialsValidateFailedError(
                "Timed out while contacting uncensoredlabs.dev. Please try again."
            ) from None
        except requests.RequestException:
            raise CredentialsValidateFailedError(
                "Unable to reach the UncensoredLabs API at uncensoredlabs.dev."
            ) from None

        status = response.status_code
        if status in (401, 403):
            raise CredentialsValidateFailedError(
                "UncensoredLabs rejected the provided key. Verify your key at https://uncensoredlabs.dev."
            )
        if status != 200:
            raise CredentialsValidateFailedError(
                f"UncensoredLabs API key check returned HTTP {status}. Please try again later."
            )
