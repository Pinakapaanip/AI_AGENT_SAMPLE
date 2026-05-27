# AI_AGENT_SAMPLE

# LocalOS AI Desktop Assistant

A local-first futuristic AI desktop assistant with Electron + React, FastAPI, Ollama, browser automation, desktop control, memory, job workflows, and Excel export. The user-facing experience is a single glowing chat interface; backend complexity stays hidden.

## Features

- Orchestrator agent for task routing, retries, status persistence, and websocket events.
- LangGraph-ready orchestration hook with a local fallback when the package is not installed.
- Specialized agents for system control, browser automation, jobs, desktop files, memory, research, email, calendar, documents, coding, content, analytics, and voice.
- Safe defaults: environment variables only, allowlisted app launches, destructive shell detection, no automatic file deletion, approval checkpoints for sensitive workflows.
- FastAPI local backend with public docs disabled.
- Electron + React desktop shell with one conversational command surface.
- Ollama-only AI path for zero API cost.
- Local SQLite by default, with optional Docker infrastructure for advanced users.

## Structure

```text
ai-operating-system/
  app/agents/              Modular specialist agents
  app/api/                 FastAPI routers and websocket endpoints
  app/config/              Environment-driven settings
  app/database/            Async SQLAlchemy engine/session/base
  app/models/              Database tables
  app/schemas/             Pydantic request/response schemas
  app/services/            LLM, events, retry, scheduler, Celery, security
  app/tools/               Reusable OS/browser/file tools
  app/workflows/           Workflow templates
  electron/                Desktop window shell
  src/                     React assistant UI
  tests/                   Unit tests
```

## Setup

### Easiest Windows Start

Double-click:

```text
RUN_DESKTOP_APP.bat
```

This starts the hidden local backend and opens the Electron desktop assistant.

For first-time Python setup, run `RUN_AI_OS.bat` once. To use local AI, install Ollama and double-click `SETUP_OLLAMA_MODEL.bat`, or run:

```powershell
ollama pull phi3:mini
```

After the first install, use:

```text
START_ONLY.bat
```

To install dependencies without starting the app, use:

```text
INSTALL_ONLY.bat
```

Manual desktop development:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-windows.txt
npm install
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\start_backend_window.ps1
npm run dev
```

## Docker

```powershell
Copy-Item .env.example .env
docker compose up --build
```

The normal experience is the Electron window. Backend routes are intentionally hidden from the user.

## Database Schemas

- `task_runs`: command, status, plan, results, error, timestamps.
- `memory_records`: namespace, text, metadata, timestamp.
- `application_records`: company, role, URL, status, score, notes, timestamp.

Tables are created automatically at API startup. For production, add Alembic migrations before long-term operation.

## Example Workflows

- `Find AI internships in Japan and apply`: routes to jobs, desktop files, browser, research, memory; pauses before real submissions.
- `Open Chrome and search YouTube for LangGraph tutorials`: launches an allowlisted browser workflow.
- `Read my emails and schedule interviews`: prepares email/calendar actions and requires provider OAuth configuration.

## Production Notes

- Replace `API_TOKEN` and `SECRET_KEY`.
- Use PostgreSQL and Redis, not SQLite.
- Configure OAuth for email/calendar before enabling send/write actions.
- Run browser automation on isolated worker machines or VMs.
- Add per-user auth, audit logging, encrypted secrets, rate limits, and RBAC before exposing outside localhost.
- Use Celery queues by agent class for scaling: browser workers, document workers, LLM workers, and lightweight API workers.
- Keep Playwright profiles encrypted and isolated per user.

## Tests

```powershell
pytest
```
