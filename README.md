# UncensoredLabs Model Provider for Dify

Use [UncensoredLabs](https://uncensoredlabs.dev) chat models in Dify apps, chatflows, workflows, and agents with a single API key and **Zero Data Retention**.

UncensoredLabs provides an OpenAI-compatible inference API at `https://uncensoredlabs.dev/v1` hosting abliterated and standard open-weight models with 1M-token context windows, tool calling, vision input, and configurable `reasoning_effort`.

- **Website:** [https://uncensoredlabs.dev](https://uncensoredlabs.dev)
- **Model Catalog:** [https://uncensoredlabs.dev/models](https://uncensoredlabs.dev/models)
- **Pricing:** [https://uncensoredlabs.dev/pricing](https://uncensoredlabs.dev/pricing)
- **Documentation:** [https://uncensoredlabs.dev/docs](https://uncensoredlabs.dev/docs)
- **Privacy Policy:** [https://uncensoredlabs.dev/privacy](https://uncensoredlabs.dev/privacy)
- **Source Repository:** [https://github.com/UncensoredLabs/dify-plugin-uncensoredlabs](https://github.com/UncensoredLabs/dify-plugin-uncensoredlabs)
- **Support:** [support@uncensoredlabs.dev](mailto:support@uncensoredlabs.dev)

## Setup & Installation

1. Create an account at [uncensoredlabs.dev](https://uncensoredlabs.dev) and generate an API key.
2. Install the **UncensoredLabs** plugin from the Dify Marketplace (or upload the packaged `.difypkg` file in **Plugins**).
3. In Dify, navigate to **Settings** → **Model Provider**, find **UncensoredLabs**, and click **Set up**.
4. Paste your **UncensoredLabs API Key** and save.
   - The plugin validates your key against `GET https://uncensoredlabs.dev/v1/models` with Bearer authentication, which consumes no tokens. Invalid keys are rejected immediately.

## Connection Requirements & Credentials

- **Required credential:** UncensoredLabs API Key (`Authorization: Bearer <API_KEY>`).
- **Endpoint:** Fixed in code to `https://uncensoredlabs.dev/v1` over HTTPS (no custom base URL configuration needed).
- **Outbound network access:** Your Dify plugin runtime must be able to reach `uncensoredlabs.dev` on port `443` (HTTPS).

## Usage

After configuring your API key, select any UncensoredLabs model in a Dify Chatbot, Agent, Chatflow, or Workflow LLM node:

- **Free-tier starter models:** `qwen4-35b-a3b-abliterated` and `mistral-5-nano-abliterated` are listed first in the model picker and include limited-time free-tier access for verified email accounts (up to 10 RPM, 2 concurrent requests, 262,144 context tokens, and 32,768 output tokens on the free tier).
- **Agent & tool workflows:** All 10 predefined models support single, multi, and streaming tool calls (`tool-call`, `multi-tool-call`, `stream-tool-call`).
- **Vision workflows:** 9 of 10 models support image inputs (`vision`); `glm-5.3-abliterated` is text-and-tools only.
- **Reasoning effort:** Configure the optional `reasoning_effort` parameter per node to control reasoning depth (`none`, `low`, `high`, or `max`, depending on model support).

## Predefined Models

Catalog metadata and list pricing (USD per 1M tokens) reflect the live `GET https://uncensoredlabs.dev/v1/models` catalog:

| Model ID | Display Name | Context | Max Output | Tools | Vision | Reasoning Efforts | Input $/1M | Output $/1M |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `qwen4-35b-a3b-abliterated` | Qwen4 35B A3B Abliterated (Free Tier) | 1,048,576 | 131,072 | Yes | Yes | `none`, `low`, `high`, `max` | $0.03 | $0.12 |
| `mistral-5-nano-abliterated` | Mistral 5 Nano Abliterated (Free Tier) | 1,048,576 | 131,072 | Yes | Yes | `low`, `high`, `max` | $0.06 | $0.24 |
| `deepseek-v4.1-flash-1214-abliterated` | DeepSeek V4.1 Flash 1214 Abliterated | 1,048,576 | 131,072 | Yes | Yes | `none`, `low`, `high`, `max` | $0.12 | $0.45 |
| `deepseek-v4.1-flash-1214` | DeepSeek V4.1 Flash 1214 | 1,048,576 | 131,072 | Yes | Yes | `none`, `low`, `high`, `max` | $0.04 | $0.12 |
| `glm-5.4-abliterated` | GLM-5.4 Abliterated | 1,048,576 | 131,072 | Yes | Yes | `low`, `high`, `max` | $1.20 | $2.20 |
| `glm-5.3-flash-abliterated` | GLM-5.3 Flash Abliterated | 1,048,576 | 131,072 | Yes | Yes | `low`, `high`, `max` | $0.12 | $0.50 |
| `glm-5.3-abliterated` | GLM-5.3 Abliterated | 1,048,576 | 131,072 | Yes | No | `low`, `high`, `max` | $1.00 | $2.00 |
| `kimi-k3.1-pro-abliterated` | Kimi K3.1 Pro Abliterated | 1,048,576 | 131,072 | Yes | Yes | `low`, `high`, `max` | $1.50 | $3.00 |
| `kimi-k3.1-pro` | Kimi K3.1 Pro | 1,048,576 | 131,072 | Yes | Yes | `low`, `high`, `max` | $0.25 | $2.50 |
| `minimax-m3.1-flash` | MiniMax M3.1 Flash | 1,048,576 | 512,000 | Yes | Yes | `low`, `high`, `max` | $0.02 | $0.08 |

## Privacy & Security

This plugin pins all outbound API requests to `https://uncensoredlabs.dev/v1` over HTTPS, sends no telemetry, and never logs API keys or user prompts. UncensoredLabs operates under Zero Data Retention. See [PRIVACY.md](PRIVACY.md) for details.

## Local Development & Testing

```bash
pip install -r requirements.txt pytest pyyaml ruff
ruff check .
pytest -q
```

## License

Apache-2.0
