# Architecture

```mermaid
flowchart TB
    subgraph laptop["Windows 11 laptop"]
        hub["MY AI HUB launcher<br/>127.0.0.1:8765"]
        subgraph chat[Chat path]
            webui[Open WebUI Desktop]
        end
        subgraph code[Coding path]
            cline["Cline in Cursor"]
            omni["OmniRoute<br/>127.0.0.1:20128"]
        end
        ollama["Ollama<br/>127.0.0.1:11434"]
        gpu[("Local models on<br/>RTX 4060 Laptop GPU")]
    end
    hub -. launches .-> webui
    hub -. launches .-> cline
    hub -. status check .-> omni
    hub -. status check .-> ollama
    webui --> ollama
    cline -->|"/v1 + Bearer key"| omni
    omni --> ollama
    ollama --> gpu
```

## Components

| Component | Responsibility |
|---|---|
| **Ollama** | Stores the models and runs inference. Both paths end here. |
| **Open WebUI** | Chat interface. Connects straight to Ollama, without the gateway. |
| **OmniRoute** | Authenticated, OpenAI-compatible gateway in front of Ollama. |
| **Cline** | Coding agent in Cursor. Uses OmniRoute as its API provider. |
| **MY AI HUB** | A Python standard-library web server and one HTML page that launch the tools and show status. |

## Request flow

**Chat:** Open WebUI → Ollama API (`127.0.0.1:11434`) → model.

**Coding:** Cline → OmniRoute (`http://127.0.0.1:20128/v1`, API key) → Ollama → model. Models are addressed as `ollama-local/<tag>`, for example `ollama-local/qwen3.5:4b`.

## The launcher

[`hub/hub.py`](../hub/hub.py) serves [`hub/index.html`](../hub/index.html) on `127.0.0.1:8765`.

- `GET /status` queries Ollama for its model list and checks that OmniRoute answers.
- `POST /launch/<action>` runs one of five fixed actions: Open WebUI, Cursor, the Cline workspace, the OmniRoute dashboard or Ollama. It accepts no arbitrary commands.
