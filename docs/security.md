# Security

This is a single-user setup on a personal machine. It is not hardened for shared or internet-facing use.

## Network exposure

Ollama and OmniRoute are used over `127.0.0.1`. When tested, neither port (11434, 20128) accepted connections on the machine's network addresses. Do not forward these ports or expose them through a tunnel.

## Authentication

- OmniRoute requires an API key. Requests with a missing or invalid key received HTTP 401 in testing.
- Ollama has **no authentication** of its own. Any program on the machine can use it.

## Launcher protections

- Binds to `127.0.0.1` only.
- Rejects requests whose `Host` header is not local.
- Requires a random per-run token for every launch request.
- Can run only a fixed list of actions.
- Refuses to be framed by other pages.

## Where data can leave the machine

Prompts sent to `ollama-local/*` models are processed by the local Ollama instance. However:

- OmniRoute can also route to online providers. Choosing a model without the `ollama-local/` prefix may send your prompt and code to a third party.
- Cursor's built-in AI features are separate from Cline and use online services.
- Each application has its own update and telemetry behaviour, which this project does not audit.

## What is kept out of this repository

API keys, `.env` files, the `.omniroute` and `.cline` data folders, databases, backups, logs, chat history, model files and third-party binaries. The [`.gitignore`](../.gitignore) blocks the common cases, but review `git status` before every commit.

If a key is ever committed, revoke it in OmniRoute and create a new one. Deleting the file in a later commit does not remove it from history.
