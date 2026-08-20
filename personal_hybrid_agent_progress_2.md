# Progress Handoff - Personal Hybrid Agent

**Date:** 2026-08-14  
**Project root:** `E:\Documents\Repositories\LocalModel`

---

## Project Goal

Build a backend-grade, local-first personal AI agent that will eventually support:

- Local memory and RAG
- Local network access from mobile devices
- Config-driven startup
- Health and metrics endpoints
- Local embedding generation
- Persistent vector storage
- Future local model integration
- Future cloud reasoning integration
- Future web search integration
- Privacy-aware routing and memory handling

---

## Current Technology Stack

- Python 3.12.10
- FastAPI
- Uvicorn
- Pydantic
- pydantic-settings
- python-dotenv
- prometheus-client
- sentence-transformers
- Local embedding model: `sentence-transformers/all-MiniLM-L6-v2`
- PostgreSQL
- pgvector
- Psycopg 3
- pgvector Python integration

---

## Current Project Structure

```text
LocalModel/
  .env
  run_server.py
  app/
    main.py
    core/
      config.py
      logging_config.py
      connection.py
      memory_scanner.py
      memory_document.py
      memory_loader.py
      memory_chunk.py
      memory_chunker.py
      embedded_memory_chunk.py
      embedding_provider.py
      test_connection.py
      test_memory_scanner.py
      test_memory_loader.py
      test_memory_chunker.py
      test_embedding_provider.py
    api/
      __init__.py
      routes/
        __init__.py
        health.py
        chat.py
        metrics.py
    middleware/
      metrics_middleware.py
  memory/
    personalData.md
  db/
    scripts/
```

---

## Configuration

Current `.env` should include the existing application, memory, and embedding configuration plus:

```env
DATABASE_HOST=localhost
DATABASE_PORT=50001
DATABASE_NAME=postgres
DATABASE_USER=postgres
DATABASE_PASSWORD=Crytek@0807
DATABASE_SCHEMA=custom_agent
```

All Personal Hybrid Agent tables should be created under:

```text
custom_agent
```

Do not use the `public` schema for project tables.

---

## AppSettings

`app/core/config.py` now contains configuration for:

### Application

```python
app_name: str
app_env: str
app_host: str
app_port: int
log_level: str
enable_metrics: bool
```

### Memory

```python
memory_enabled: bool
memory_path: str
memory_allowed_extensions: str
memory_chunk_size: int
memory_chunk_overlap: int
```

### Embeddings

```python
embedding_model: str
embedding_device: str
embedding_batch_size: int
```

### PostgreSQL

```python
database_host: str
database_port: int
database_name: str
database_user: str
database_password: str
database_schema: str
```

The `@model_validator(mode="after")` validation belongs inside the `AppSettings` class and is used for configuration rules that depend on the completed settings object.

Examples include:

- chunk size must be greater than zero
- overlap cannot be negative
- overlap must be smaller than chunk size
- embedding batch size must be greater than zero
- database port must be greater than zero
- database schema cannot be empty

Settings continue to be exposed through:

```python
get_settings()
```

with `@lru_cache`.

---

## Logging Fix - Completed

There was a Uvicorn access-log formatting error caused by configuring a normal logging formatter with fields such as:

```text
%(client_addr)s
%(request_line)s
%(status_code)s
```

Uvicorn emits those access details through its own access formatter.

The fix was to configure the access formatter using:

```python
"()": "uvicorn.logging.AccessFormatter"
```

with `fmt` instead of a normal formatter definition.

The `/chat` request itself had already been succeeding with HTTP 200; only access-log formatting was failing.

The fix was confirmed working.

---

## Health and Readiness - Completed

Available endpoints:

```text
GET /health
GET /health/liveness
GET /health/readiness
GET /metrics
POST /chat
```

Readiness checks the memory directory.

---

## Memory Scanner - Completed

`app/core/memory_scanner.py`

Responsibilities:

- reads memory configuration
- resolves relative and absolute paths
- recursively scans the memory directory
- filters allowed file extensions
- logs invalid-path warnings instead of crashing

---

## Memory Loader - Completed

Files:

```text
app/core/memory_document.py
app/core/memory_loader.py
```

`MemoryDocument` contains:

```python
source: Path
content: str
file_name: str
file_extension: str
size_bytes: int
```

---

## Memory Chunking - Completed

Files:

```text
app/core/memory_chunk.py
app/core/memory_chunker.py
```

`MemoryChunk` contains:

```python
chunk_id: str
source: Path
file_name: str
chunk_index: int
content: str
character_count: int
```

Chunk IDs are generated using SHA-256 from:

```text
source + chunk index + content
```

The chunker:

- preserves paragraph boundaries where possible
- uses overlap
- avoids beginning overlaps mid-word
- handles oversized paragraphs
- treats chunk size as a maximum rather than a required target

Current configuration:

```env
MEMORY_CHUNK_SIZE=1000
MEMORY_CHUNK_OVERLAP=150
```

---

## Local Embeddings - Completed

Files:

```text
app/core/embedded_memory_chunk.py
app/core/embedding_provider.py
```

Embedding model:

```text
sentence-transformers/all-MiniLM-L6-v2
```

Device:

```text
cpu
```

Embedding dimension:

```text
384
```

The provider:

- loads the embedding model locally
- embeds batches
- normalizes vectors
- converts NumPy arrays to Python lists
- preserves association with the original `MemoryChunk`

Embedding generation has been successfully tested.

---

## Database Direction - Changed

The original handoff proposed ChromaDB for persistent vector storage.

That plan has now been intentionally replaced with:

```text
PostgreSQL + pgvector
```

Reasoning:

- durable relational storage and vectors in one database
- metadata and future relational agent state can live together
- easier future filtering and joins
- suitable for conversation memory, ingestion state, auth, and other agent data
- keeps the vector-store implementation backend-grade and extensible

No ChromaDB implementation should be added.

---

## PostgreSQL + pgvector - Completed Setup

PostgreSQL is installed and reachable.

Database:

```text
postgres
```

Schema for all project tables:

```text
custom_agent
```

pgvector extension was enabled with:

```sql
CREATE EXTENSION vector;
```

Verification query:

```sql
SELECT extname, extversion
FROM pg_extension
WHERE extname = 'vector';
```

Confirmed result:

```text
vector,0.8.6
```

---

## PostgreSQL Connection Layer - Completed

Created:

```text
app/core/connection.py
```

The connection layer:

- loads settings through `get_settings()`
- connects using Psycopg 3
- uses the configured PostgreSQL host/port/database/user/password
- registers pgvector using:

```python
register_vector(connection)
```

Design decision:

Do not rely on PostgreSQL `search_path` for application tables.

Prefer explicit schema-qualified names such as:

```sql
custom_agent.memory_chunks
```

This prevents accidental reads/writes to `public`.

---

## Database Connection Test - Completed

Created:

```text
app/core/test_connection.py
```

The test verifies:

- PostgreSQL connectivity
- current database
- current user
- pgvector extension availability/version

Confirmed output:

```text
Database      : postgres
User          : postgres
pgvector      : 0.8.6
Connection    : SUCCESS

Process finished with exit code 0
```

---

## Current Working Pipeline

```text
Markdown files
   ↓
MemoryScanner
   ↓
list[Path]
   ↓
MemoryLoader
   ↓
list[MemoryDocument]
   ↓
MemoryChunker
   ↓
list[MemoryChunk]
   ↓
EmbeddingProvider
   ↓
list[EmbeddedMemoryChunk]
```

The persistence layer is the next missing piece:

```text
EmbeddedMemoryChunk
   ↓
PostgresVectorStore
   ↓
custom_agent.memory_chunks
   ↓
Semantic vector query
   ↓
Top matching memory chunks
```

---

## Next Step

### Step 14 - Persistent Vector Storage with PostgreSQL + pgvector

Start with table creation.

Recommended SQL file:

```text
db/scripts/init_vector_store.sql
```

Initial table design:

```sql
CREATE SCHEMA IF NOT EXISTS custom_agent;

CREATE TABLE IF NOT EXISTS custom_agent.memory_chunks (
    chunk_id TEXT PRIMARY KEY,
    content TEXT NOT NULL,
    source_path TEXT NOT NULL,
    file_name TEXT NOT NULL,
    chunk_index INTEGER NOT NULL,
    character_count INTEGER NOT NULL,
    embedding VECTOR(384) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

Do not add HNSW or IVFFlat indexing yet.

First establish correctness using exact pgvector search.

---

## After Table Creation

Implement:

```text
app/core/vector_store.py
app/core/test_vector_store.py
```

The first `PostgresVectorStore` implementation should support:

1. inserting one embedded chunk
2. upserting by stable `chunk_id`
3. re-ingesting the same chunk without duplication
4. updating an existing chunk
5. preserving chunk metadata
6. querying using a 384-dimensional embedding
7. cosine-distance semantic retrieval
8. returning top matching memory chunks

Likely vector query shape:

```sql
SELECT
    chunk_id,
    content,
    source_path,
    file_name,
    chunk_index,
    character_count,
    embedding <=> %s AS distance
FROM custom_agent.memory_chunks
ORDER BY embedding <=> %s
LIMIT %s;
```

`<=>` will be used for cosine distance.

---

## Vector Indexing - Later

Do not create an ANN index before correctness is established.

Once ingestion and retrieval are verified, consider:

```sql
CREATE INDEX memory_chunks_embedding_hnsw_idx
ON custom_agent.memory_chunks
USING hnsw (embedding vector_cosine_ops);
```

This should be a later optimization, not part of the first persistence test.

---

## Important Design Decisions

- Python 3.12 remains the runtime.
- FastAPI remains the backend framework.
- Keep configuration in `.env`.
- Keep observability/logging separate from business logic.
- Keep scanner, loader, chunker, embeddings, connections, and storage as separate components.
- Use local CPU embeddings initially.
- Use normalized vectors.
- Keep stable chunk IDs for upsert/deduplication.
- PostgreSQL is the durable application data store.
- pgvector is the vector-search layer.
- All project tables belong in `custom_agent`.
- Explicitly schema-qualify SQL table names.
- Do not add ChromaDB.
- Do not add ANN indexes until exact retrieval works correctly.

---

## Commands Used for Testing

```powershell
python run_server.py

python -m app.core.test_memory_scanner
python -m app.core.test_memory_loader
python -m app.core.test_memory_chunker
python -m app.core.test_embedding_provider
python -m app.core.test_connection
```

---

## Latest Confirmed State

Everything through local embedding generation is working.

The Uvicorn access logging problem has been fixed.

PostgreSQL connectivity is working.

pgvector `0.8.6` is installed and available.

The Python connection layer is working and pgvector registration succeeds.

The project is ready to begin:

```text
custom_agent.memory_chunks
```

table creation and PostgreSQL-backed vector-store implementation.

---

## Tomorrow - Resume Here

Start with:

```text
db/scripts/init_vector_store.sql
```

Create:

```text
custom_agent.memory_chunks
```

with:

```text
VECTOR(384)
```

Then verify the schema before starting `vector_store.py`.
