# Local AI Hub

A locally hosted, multi-model AI workspace integrating Open WebUI, Ollama, OmniRoute and Cline for AI chat and **agent-assisted software development**.

This project **integrates existing software**. I did not develop Open WebUI, Ollama, OmniRoute, Cline, Cursor or any of the models. My work is the installation, integration, configuration, testing and local deployment on a Windows 11 laptop, plus a small launcher page that ties the pieces together.

![MY AI HUB launcher page showing service status and the three local models](docs/images/ai-hub.png)

## What it does

- **AI chat:** Open WebUI talks directly to Ollama, with a choice of three local models.
- **Agent-assisted coding:** Cline, inside Cursor, reaches the same models through OmniRoute's authenticated, OpenAI-compatible API.
- **One launcher:** the "MY AI HUB" page opens each tool and shows whether Ollama and OmniRoute are running.

## Architecture

```mermaid
flowchart LR
    user([User]) --> hub["MY AI HUB<br/>launcher :8765"]
    hub -. opens .-> webui[Open WebUI Desktop]
    hub -. opens .-> cursor[Cursor + Cline]
    webui -->|Ollama API| ollama["Ollama :11434"]
    cursor -->|"OpenAI-compatible API<br/>+ API key"| omni["OmniRoute :20128"]
    omni --> ollama
    ollama --> models[("Qwen2.5 Coder 7B<br/>Qwen3.5 4B<br/>DeepSeek R1 7B")]
```

Ollama and OmniRoute listen on the loopback interface. Details are in [docs/architecture.md](docs/architecture.md).

## Stack

| Component | Version | Role |
|---|---|---|
| Open WebUI Desktop | 0.1.4 | Chat interface |
| Ollama | 0.40.21 | Local model runtime |
| OmniRoute | 3.8.55 | Local API gateway |
| Cursor | 3.33.38 | Code editor |
| Cline | 4.1.28 | Coding agent extension |
| Windows | 11 | Host OS |

| Model | Ollama tag | Download size |
|---|---|---|
| Qwen2.5 Coder 7B | `qwen2.5-coder:7b` | 4.7 GB |
| Qwen3.5 4B | `qwen3.5:4b` | 3.3 GB |
| DeepSeek R1 7B | `deepseek-r1:7b` | 4.7 GB |

## Verified on this machine

- All three models answer through Ollama, running fully on the GPU with an 8192-token context.
- OmniRoute rejects requests with a missing or invalid API key (HTTP 401).
- Cline completed planning requests through OmniRoute with all three models.
- Cline created a Python file in the workspace using **Qwen3.5 4B**.
- The launcher page reports live Ollama and OmniRoute status and lists installed models.

## Limitations

- **Agentic file editing worked only with Qwen3.5 4B.** In testing, Qwen2.5 Coder 7B printed its tool call as plain text, and DeepSeek R1 7B printed code, so neither created the file.
- Small local models make mistakes that larger hosted models often avoid. Review every change before accepting it.
- The 8192-token context limits how much code a model can consider at once.
- Switching models means loading another one into 8 GB of VRAM, which adds a delay.
- The launcher is Windows-only and expects the default install paths.

## Hardware

Tested on an NVIDIA GeForce RTX 4060 Laptop GPU (8 GB VRAM) with 32 GB RAM. The three models need about 13 GB of disk space.

## Setup

1. Install Ollama and pull the three models.
2. Install Open WebUI Desktop and connect it to Ollama.
3. Install OmniRoute, add Ollama as a provider and create an API key.
4. Install Cline in Cursor and point it at OmniRoute.
5. Run the launcher: `python hub/hub.py`

Full instructions: [docs/setup.md](docs/setup.md). Security notes: [docs/security.md](docs/security.md).

## Credits

- [Open WebUI](https://github.com/open-webui/open-webui)
- [Ollama](https://github.com/ollama/ollama)
- [OmniRoute](https://github.com/cheaper-inference/OmniRoute)
- [Cline](https://github.com/cline/cline)
- [Cursor](https://cursor.com/)
- [Qwen](https://github.com/QwenLM)
- [DeepSeek](https://github.com/deepseek-ai)

Licensing and attribution details are in [NOTICE.md](NOTICE.md). This project is not affiliated with or endorsed by any of them.
