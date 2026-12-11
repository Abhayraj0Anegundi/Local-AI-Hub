# Setup

An overview of how this deployment is configured. Follow each project's own documentation for installer details.

## Prerequisites

- Windows 11
- A GPU with 8 GB VRAM (tested: RTX 4060 Laptop) and about 13 GB of free disk space for models
- [Node.js](https://nodejs.org/) (tested: 24) for OmniRoute
- [Python](https://www.python.org/) 3.9 or later (tested: 3.14) for the launcher
- [Cursor](https://cursor.com/)

## 1. Ollama

Install [Ollama](https://github.com/ollama/ollama), then set these user environment variables and restart it:

```powershell
[Environment]::SetEnvironmentVariable("OLLAMA_HOST", "127.0.0.1:11434", "User")
[Environment]::SetEnvironmentVariable("OLLAMA_CONTEXT_LENGTH", "8192", "User")
```

Pull the models:

```powershell
ollama pull qwen2.5-coder:7b
ollama pull qwen3.5:4b
ollama pull deepseek-r1:7b
```

## 2. Open WebUI

Install [Open WebUI Desktop](https://github.com/open-webui/desktop), create the local account, and set the Ollama connection to `http://127.0.0.1:11434`. The models then appear in the model selector.

## 3. OmniRoute

```powershell
npm install -g omniroute@3.8.55
omniroute serve
```

In the dashboard at `http://127.0.0.1:20128`:

1. Set a dashboard password.
2. Add the local Ollama provider, pointing at your Ollama instance.
3. Create an API key for Cline.

Make sure API key enforcement is on (`REQUIRE_API_KEY=true` in the `.env` file in your `.omniroute` user folder), then restart OmniRoute.

## 4. Cline

Install the [Cline](https://github.com/cline/cline) extension in Cursor and configure:

| Setting | Value |
|---|---|
| API Provider | OpenAI Compatible |
| Base URL | `http://127.0.0.1:20128/v1` |
| API Key | the key created in OmniRoute |
| Model ID | `ollama-local/qwen3.5:4b` |
| Context window | 8192 |
| Max output tokens | 2048 |

Enter the key only in Cline's settings. Never put it in a project file.

## 5. Launcher

`hub/hub.py` assumes the default per-user install locations of Cursor, Open WebUI and Ollama. Edit `CLINE_WORKSPACE` near the top of the file to point at your own coding folder, then run:

```powershell
python hub/hub.py
```

It opens `http://127.0.0.1:8765`. For a double-click launcher, create a desktop shortcut that runs `pythonw.exe` with the full path to `hub.py`.

## Check that it works

```powershell
ollama list
curl.exe -i http://127.0.0.1:20128/v1/models
```

The first command lists the three models. The second sends no API key, so a correctly secured OmniRoute should refuse it with `401`.

In Cline, ask in Plan mode for a one-sentence reply. Then, in Act mode, ask it to create a small file in an empty test folder.
