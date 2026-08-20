# Hybrid Personal Agent - Progress Checkpoint

Date: 2026-07-12
Project folder: `E:\Documents\Repositories\LocalModel`
Python: `3.12.10`

## Goal

Build a backend-style local-first personal AI agent that:

- runs on the local machine;
- can later be accessed from mobile devices over the same LAN/Wi-Fi;
- stores personal memory locally;
- uses RAG over local files and documents;
- can later use a local LLM for routing, summarization, privacy filtering, and prompt building;
- can optionally call a cloud model for high-quality reasoning;
- can later support web search and additional document formats like PDF, DOCX, and images.

The project is intentionally being built like a proper backend service, not a quick toy script.

---

## Completed Foundation

### 1. Python and dependencies

Installed and confirmed:

```text
Python 3.12.10
pip 26.1.2
```

Installed backend dependencies:

```powershell
python -m pip install fastapi uvicorn pydantic python-dotenv
python -m pip install pydantic-settings prometheus-client
python -m pip install pyyaml
```

Current dependency purpose:

| Package | Purpose |
|---|---|
| `fastapi` | Backend API framework |
| `uvicorn` | Runs the FastAPI server |
| `pydantic` | Request/response validation |
| `python-dotenv` | `.env` loading support |
| `pydantic-settings` | Typed app configuration from `.env` |
| `prometheus-client` | Prometheus/Grafana-style metrics |
| `pyyaml` | Reads YAML config files |

---

## Current Project Structure

Current relevant structure:

```text
LocalModel/
  .env
  run_server.py
  config/
    memory_sources.yaml
  app/
    main.py
    api/
      __init__.py
      routes/
        __init__.py
        chat.py
        health.py
        metrics.py
    core/
      config.py
      logging_config.py
      memory_source_config.py
      memory_source_scanner.py
      test_memory_scanner.py
    middleware/
      metrics_middleware.py
      request_logging_middleware.py
  db/
  memory/
    personalData.md
  scripts/
  Endpoints.http
```

Note: `test_memory_scanner.py` is currently inside `app/core/`. It may later be moved to `scripts/`, but it works for now.

---

## Configuration Setup

### `.env`

Location:

```text
E:\Documents\Repositories\LocalModel\.env
```

Current content:

```env
APP_NAME="Personal Hybrid Agent"
APP_ENV=local
APP_HOST=127.0.0.1
APP_PORT=8000
LOG_LEVEL=INFO
ENABLE_METRICS=true
```

Meaning:

| Key | Meaning |
|---|---|
| `APP_NAME` | App display name used in Swagger/health logs |
| `APP_ENV` | Current environment, currently `local` |
| `APP_HOST` | Host bind address, currently PC-only `127.0.0.1` |
| `APP_PORT` | App port, currently `8000` |
| `LOG_LEVEL` | Logging level |
| `ENABLE_METRICS` | Intended toggle for metrics exposure |

Later, for LAN/mobile access, change:

```env
APP_HOST=0.0.0.0
```

Then phone can access the app by:

```text
http://<PC_LOCAL_IP>:8000
```

---

## Config Loader

File:

```text
app/core/config.py
```

Purpose:

- Loads app settings from `.env`.
- Provides a cached `get_settings()` function.
- Keeps host, port, environment, app name, logging level, and metrics config centralized.

Important design:

```python
@lru_cache
def get_settings() -> AppSettings:
    return AppSettings()
```

This ensures settings are loaded once and reused.

---

## Single-Command Startup

File:

```text
run_server.py
```

Purpose:

Run the app with one command:

```powershell
python run_server.py
```

It loads `.env` using `get_settings()` and starts Uvicorn with:

```python
uvicorn.run(
    "app.main:app",
    host=settings.app_host,
    port=settings.app_port,
    reload=settings.app_env == "local",
    log_level=settings.log_level.lower(),
)
```

Confirmed working log:

```text
Uvicorn running on http://127.0.0.1:8000
Application startup complete.
```

---

## FastAPI App Setup

File:

```text
app/main.py
```

Responsibilities:

- Create FastAPI app.
- Load app settings.
- Configure logging.
- Register middlewares.
- Register routers.

Currently registered routers:

```python
app.include_router(health.router)
app.include_router(chat.router)
app.include_router(metrics.router)
```

Currently registered middlewares:

```python
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(MetricsMiddleware)
```

Available URLs:

```text
http://127.0.0.1:8000/
http://127.0.0.1:8000/docs
http://127.0.0.1:8000/health
http://127.0.0.1:8000/health/readiness
http://127.0.0.1:8000/health/liveness
http://127.0.0.1:8000/chat
http://127.0.0.1:8000/metrics
```

---

## Routes Completed

### Health route

File:

```text
app/api/routes/health.py
```

Endpoints:

```text
GET /health
GET /health/readiness
GET /health/liveness
```

Current `/health` response:

```json
{
  "status": "ok",
  "app": "Personal Hybrid Agent",
  "environment": "local"
}
```

Current readiness response:

```json
{
  "status": "ready",
  "checks": {
    "config": "ok"
  }
}
```

Later readiness will include checks for:

- SQLite;
- Chroma/vector DB;
- local model runtime;
- cloud API config;
- memory source availability.

### Chat route

File:

```text
app/api/routes/chat.py
```

Endpoint:

```text
POST /chat
```

Current request body:

```json
{
  "message": "hello"
}
```

Current response:

```json
{
  "answer": "You said: hello"
}
```

Important note from debugging:

When using IntelliJ/PyCharm HTTP client, include:

```http
Content-Type: application/json
```

Correct HTTP client request:

```http
POST http://127.0.0.1:8000/chat
Content-Type: application/json

{
  "message": "hello"
}
```

Without the header, FastAPI may return `422 Unprocessable Entity` because it receives the JSON-looking body as plain text.

### Metrics route

File:

```text
app/api/routes/metrics.py
```

Endpoint:

```text
GET /metrics
```

Purpose:

Expose Prometheus-style metrics text that can later be scraped by Prometheus and visualized in Grafana.

Confirmed visible in Swagger and browser.

---

## Metrics Completed

### Chat counter

File:

```text
app/api/routes/chat.py
```

Metric:

```text
agent_chat_requests_total
```

Purpose:

Counts every successful `/chat` endpoint invocation.

Confirmed working. After two chat calls, metric showed count `2`.

### HTTP request metrics middleware

File:

```text
app/middleware/metrics_middleware.py
```

Metrics:

```text
http_requests_total
http_request_duration_seconds
```

Labels:

```text
method
path
status_code
```

Purpose:

Tracks request count and duration across endpoints like:

```text
GET /health
POST /chat
GET /metrics
```

This gives a Grafana/Prometheus-friendly backend foundation.

---

## Logging Completed

### Logging config

File:

```text
app/core/logging_config.py
```

Purpose:

Centralized logging setup using:

```text
timestamp | level | logger-name | message
```

Example confirmed startup log:

```text
2026-07-12 14:21:40,215 | INFO | app.main | Starting Personal Hybrid Agent in local environment
```

### Request logging middleware

File:

```text
app/middleware/request_logging_middleware.py
```

Purpose:

Logs each request with method, path, status code, and duration.

Example expected style:

```text
GET /health completed with 200 in 0.0012s
POST /chat completed with 200 in 0.0120s
```

---

## Memory Source Registry Design

Instead of hardcoding memory files, the project uses a **memory source registry**.

Goal:

- Avoid manually copying every file into the app.
- Support directories and files as sources.
- Support multiple formats later: `.md`, `.txt`, `.pdf`, `.docx`, images, etc.
- Store original source path as metadata during ingestion.

### Registry file

Location:

```text
config/memory_sources.yaml
```

Current content:

```yaml
sources:
  - name: personal_memory_md
    type: directory
    path: memory
    category: personal_memory
    allowed_extensions:
      - .md
      - .txt
    recursive: true
    enabled: true
```

Meaning:

| Field | Meaning |
|---|---|
| `name` | Unique source name |
| `type` | `directory` or `file` |
| `path` | Source path, relative to project root or absolute |
| `category` | Memory category tag |
| `allowed_extensions` | File types to include |
| `recursive` | Whether nested folders are scanned |
| `enabled` | Toggle source on/off |

Important fixed issue:

The `config` folder must be at project root:

```text
LocalModel/config/memory_sources.yaml
```

Not here:

```text
LocalModel/app/config/memory_sources.yaml
```

This issue was debugged using a `debug.py` path script.

---

## Memory Files

Created:

```text
memory/personalData.md
```

Current purpose:

Starter personal memory file containing:

- profile;
- project goal;
- response preferences;
- dislike of vague theory;
- preference for step-by-step backend-style implementation.

This file is currently discoverable by the memory scanner.

---

## Memory Source Config Loader

File:

```text
app/core/memory_source_config.py
```

Purpose:

- Reads `config/memory_sources.yaml`.
- Validates it using Pydantic models.
- Converts YAML into typed Python objects.
- Resolves project root from the code location so it works even if PyCharm runs from a different working directory.

Important implementation detail:

```python
PROJECT_ROOT = Path(__file__).resolve().parents[2]
```

For:

```text
E:\Documents\Repositories\LocalModel\app\core\memory_source_config.py
```

this resolves:

```text
PROJECT_ROOT = E:\Documents\Repositories\LocalModel
```

This fixed issues caused by PyCharm using unexpected working directories.

---

## Memory Source Scanner

File:

```text
app/core/memory_source_scanner.py
```

Purpose:

- Loads the memory source registry.
- Resolves relative paths from project root.
- Scans configured directories/files.
- Filters by allowed extensions.
- Returns discovered file paths.

Current successful output from test:

```text
Discovered memory files:
- E:\Documents\Repositories\LocalModel\memory\personalData.md
```

This confirms:

```text
memory_sources.yaml
   ↓
source: personal_memory_md
   ↓
resolved path: E:\Documents\Repositories\LocalModel\memory
   ↓
found: personalData.md
   ↓
extension .md allowed
   ↓
returned file successfully
```

Temporary debug prints were added to diagnose path issues and should now be removed from `memory_source_scanner.py`.

Clean scanner should only return files, not print debug lines.

---

## Important Bugs Fixed

### 1. Python path escape bug

Bad hardcoded path:

```python
"E:\Documents\Repositories\LocalModel\app\config\memory_sources.yml"
```

Issue:

`` came from `\a` in `\app`, because Python treats backslashes as escape sequences.

Better approaches:

```python
r"E:\Documents\Repositories\LocalModel\config\memory_sources.yaml"
```

or:

```python
"E:/Documents/Repositories/LocalModel/config/memory_sources.yaml"
```

or better: avoid hardcoded absolute paths and use `PROJECT_ROOT`.

### 2. Wrong config folder location

Initially `memory_sources.yaml` was created under:

```text
LocalModel/app/config
```

but code expected:

```text
LocalModel/config
```

Moved it to root-level `config/`.

### 3. PyCharm working directory issue

Relative paths like:

```python
Path("config/memory_sources.yaml")
```

can resolve incorrectly if PyCharm runs the script from `app/core`.

Fixed by computing:

```python
PROJECT_ROOT = Path(__file__).resolve().parents[2]
```

and resolving paths from there.

---

## Loader Concept Discussed

Scanner only finds files.

Loaders will read actual file contents.

Planned loader design:

```text
scanner discovers files
   ↓
loader registry selects loader by extension
   ↓
loader extracts content + metadata
   ↓
chunker splits text
   ↓
embedder creates vectors
   ↓
vector DB stores chunks
```

Planned loader types:

| File type | Loader |
|---|---|
| `.md`, `.txt` | Text/Markdown loader |
| `.pdf` | PDF loader, likely page-level metadata |
| `.docx` | DOCX loader |
| `.png`, `.jpg` | OCR or vision-caption loader later |

Next loader to implement:

```text
TextDocumentLoader for .md and .txt
```

It should output something like:

```python
LoadedDocument(
    content="...file text...",
    metadata={
        "source_path": "E:/Documents/Repositories/LocalModel/memory/personalData.md",
        "file_type": ".md",
        "category": "personal_memory",
        "source_name": "personal_memory_md"
    }
)
```

---

## Next Pending Step

Next step to continue from:

```text
Create first document loader for .md and .txt files.
```

Suggested files to create next:

```text
app/core/document_loader.py
```

or a cleaner structure:

```text
app/ingestion/
  __init__.py
  models.py
  loaders.py
```

Recommended next implementation:

1. Create `app/ingestion/` package.
2. Create `LoadedDocument` model.
3. Create `TextDocumentLoader`.
4. Create a loader registry that maps:

```text
.md  -> TextDocumentLoader
.txt -> TextDocumentLoader
```

5. Create test script that:

```text
discover_files()
   ↓
load each file
   ↓
print content preview + metadata
```

Expected result after next step:

```text
Loaded documents:
- source: memory/personalData.md
- type: .md
- content preview: # Personal Data ...
```

---

## Current Operating Style

User prefers:

- small steps;
- one step at a time;
- detailed explanations of what each step does;
- backend-style architecture;
- opportunity to ask conceptual questions before moving forward;
- not rushing too many implementation steps at once.

