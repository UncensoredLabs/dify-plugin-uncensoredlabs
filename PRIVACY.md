# Privacy Policy

This plugin connects Dify to the **UncensoredLabs** inference API (`https://uncensoredlabs.dev/v1`).

## Data Sent by This Plugin

When you configure and use this plugin in Dify, it transmits the following over HTTPS exclusively to `https://uncensoredlabs.dev`:

- **API Key:** The UncensoredLabs API key you enter in Dify is sent in the `Authorization: Bearer` header to authenticate credential checks (`GET /v1/models`) and chat completion requests (`POST /v1/chat/completions`). Dify stores the key as an encrypted secret credential.
- **Inference Requests:** Prompts, system instructions, conversation history, tool definitions and tool call results, images included in chat messages, and generation parameters (such as temperature, max tokens, and reasoning effort) for the model you select.

The API endpoint is fixed in code to `https://uncensoredlabs.dev/v1` and cannot be redirected to arbitrary hosts. This plugin does not transmit data to any other third party, does not include telemetry or analytics, and does not write API keys or user prompts to disk or logs.

## Data Not Collected by This Plugin

This plugin itself does not collect, store, log, or retain personal data, API keys, prompts, or model outputs. Dify independently manages its own credential store, application logs, and conversation history according to your Dify deployment settings.

## Zero Data Retention at UncensoredLabs

UncensoredLabs operates with **Zero Data Retention (ZDR)**: prompts and completions are processed in memory to serve your request and are not logged, stored, or used to train or fine-tune models.

For full details on UncensoredLabs account data handling and privacy practices, see the [UncensoredLabs Privacy Policy](https://uncensoredlabs.dev/privacy).

## Contact

For privacy or support inquiries, contact [support@uncensoredlabs.dev](mailto:support@uncensoredlabs.dev).
