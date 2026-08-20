# Hybrid Personal Agent Project Notes

Date: 2026-07-07  
User: Vivek Kumar  
Project theme: Local-first personal AI agent with memory, RAG, web access, and optional cloud reasoning.

---

## 1. Main Goal

Build a DIY personal AI agent that:

- Runs mostly locally.
- Understands personal context, behavior, likes/dislikes, routines, and goals.
- Can remember information provided through Markdown files and day-to-day chats.
- Can answer based on local memory and documents.
- Can optionally use internet/web search for current information.
- Can optionally call a stronger cloud model for high-quality reasoning.
- Keeps private memory and source data local by default.

The best direction identified was **not training**, but a **hybrid memory agent architecture**.

---

## 2. Hardware Configuration

User machine:

```text
RAM: 32 GB, 6 GHz
GPU: RTX 5070 Ti, 16 GB VRAM
CPU: Intel i7 15th gen
Cooling: high-end / next-level cooling
```

Practical model fit:

| Model Size | Practicality on this machine | Notes |
|---:|---|---|
| 7B / 8B | Excellent | Fast local assistant, good for routing and memory tasks |
| 14B | Very good | Best daily balance for local coding and reasoning |
| 30B / 32B | Possible/good | Stronger, slower, may need partial CPU/RAM offload |
| 70B | Technically possible only with aggressive quantization/offload | Not ideal for daily use; likely slow and RAM constrained |

Best recommendation:

```text
Use 7B/14B locally for routing, summarization, memory extraction, prompt building.
Use 14B/32B locally for heavier private tasks.
Use cloud model for difficult reasoning, architecture, writing, and planning.
```

---

## 3. What Is a Parameter?

A parameter is a learned number inside the model.

Simple analogy:

```text
Parameter = one tiny adjustable knob
Training = adjusting billions of knobs
Inference = using those adjusted knobs to generate answers
7B model = 7 billion learned knobs
70B model = 70 billion learned knobs
```

Parameter count is not the only quality measure. Training data, architecture, context length, quantization, tools, and RAG quality matter a lot.

Approximate model weight sizes:

| Precision | 70B Weight Size |
|---|---:|
| FP32 | ~280 GB |
| FP16 / BF16 | ~140 GB |
| INT8 | ~70 GB |
| 4-bit | ~35 GB |
| 3-bit | ~26 GB |
| 2-bit | ~17.5 GB |

Important: runtime needs additional memory for KV cache, context window, buffers, OS, apps, and agent tooling.

---

## 4. RAG Basics

RAG means Retrieval-Augmented Generation.

The model does not permanently learn your documents. Instead, the system retrieves relevant information and injects it into the prompt.

### Ingestion flow

```text
Documents / notes / repo / life data
   ↓
Load text
   ↓
Clean text
   ↓
Split into chunks
   ↓
Create embeddings
   ↓
Store chunks + vectors + metadata in vector DB
```

### Query flow

```text
User question
   ↓
Embed question
   ↓
Retrieve similar chunks
   ↓
Build prompt with retrieved context
   ↓
LLM answers using context
   ↓
Return answer + sources
```

Key point:

```text
You do not train the model on your repo or life data first.
You index it, retrieve relevant pieces, and give those pieces to the model at answer time.
```

---

## 5. Coding-Agent / Windsurf-Like Understanding

A Windsurf/Cursor/Cline-style coding agent usually does not train on your repo.

It works by:

```text
1. Scanning the workspace
2. Reading filenames, folders, imports, symbols, open files
3. Building indexes
4. Tracking current file, cursor, terminal output, git diff, and errors
5. Retrieving relevant context when asked
6. Sending selected context to the model
7. Applying edits
8. Running tests/builds
9. Feeding errors back to the model
10. Iterating
```

For a repo with 30 files and around 3,000 lines each, the model should not load all ~90,000 lines at once.

Correct workflow:

```text
Repo → index/search/RAG → retrieve relevant files/chunks → model edits/debugs targeted parts
```

Recommended local coding-agent stack:

```text
VS Code
+ Continue / Cline / Roo Code / Aider
+ Ollama / LM Studio / llama.cpp
+ Qwen Coder 14B or 32B
+ local repo index / RAG
+ terminal + git + test runner tools
```

---

## 6. Personal Agent: Memory Design

The user wants an agent that understands behavior, likes/dislikes, routines, and ongoing goals.

Best architecture:

```text
RAG + structured memory + conversation summaries + memory extraction + optional web tools
```

Training is not needed initially.

### Two types of memory

```text
1. Long-term memory
   Stable facts, preferences, routines, goals, relationships, projects.

2. Episodic memory
   Things that happened: chats, decisions, daily logs, tasks, events.
```

### Recommended memory categories

```text
Profile memory:
- name
- profession
- timezone
- preferred language
- response style
- technical skill level

Preference memory:
- likes
- dislikes
- communication preferences
- learning preferences

Routine memory:
- daily/weekly habits
- work patterns
- study patterns

Goal memory:
- long-term goals
- current learning goals
- project goals

Project memory:
- active projects
- decisions made
- next steps
- blockers

Episodic memory:
- daily conversations
- events
- decisions
- summaries
```

---

## 7. Best Architecture Identified: Hybrid Agent

The strongest recommendation for this project:

```text
Local memory/RAG + local prompt-prep model + cloud reasoning model
```

Plain English:

```text
Your laptop stores and controls your personal memory.
A small local model retrieves, summarizes, sanitizes, and prepares context.
Only the needed context is sent to a cloud model when high-quality reasoning is needed.
The answer comes back.
New useful memories are extracted and saved locally.
```

### High-level architecture

```text
User message
   ↓
Local router
   ↓
Local structured memory + vector RAG
   ↓
Local model summarizes/selects context
   ↓
Privacy filter
   ↓
Optional web search
   ↓
Cloud model answers
   ↓
Local model extracts durable memories
   ↓
Save memory locally
```

### Role split

```text
Local DB / files:
Source of truth for personal memory.

Local vector DB:
Semantic search over notes, chats, docs, and memories.

Local model:
Router, summarizer, memory extractor, prompt builder, privacy guard.

Cloud model:
High-quality reasoning engine.

Web tool:
Current/latest external knowledge.
```

---

## 8. Why Not Fine-Tune / Train First?

For this project, training is the wrong first tool.

Use external memory instead because it is:

```text
- editable
- deletable
- explainable
- updateable instantly
- cheaper
- safer for personal data
- easier to cite/source
```

Fine-tuning may be useful much later for style or behavior, but not for remembering personal facts.

Best rule:

```text
Do not train first.
Build memory first.
```

---

## 9. Local + Cloud Prompt Augmentation

Yes, the local model should help prepare better prompts for the cloud model.

The local model acts like a chief of staff:

```text
1. Classify the user intent
2. Decide whether memory is needed
3. Retrieve relevant memories/docs
4. Summarize long memories
5. Remove irrelevant or sensitive details
6. Decide whether web search is needed
7. Build a compact cloud prompt
8. Extract new memories after the answer
```

Example prepared cloud prompt:

```text
System:
You are helping Vivek build a local-first personal AI agent.
Use the provided memory as context.
Do not invent personal facts.
Be practical and concise.

Relevant memory:
- User is a backend senior engineer.
- User is building a local-first personal AI agent.
- User prefers crisp, practical answers.
- User has 32 GB RAM and RTX 5070 Ti with 16 GB VRAM.
- User wants local RAG plus cloud reasoning.

Current question:
Should I use Qdrant or Chroma for my personal agent?

Answer format:
- direct recommendation
- why
- tradeoffs
- implementation path
```

---

## 10. Privacy Levels

Recommended trust levels:

```text
Level 0: fully local answer
Level 1: send sanitized memory summary to cloud
Level 2: send exact retrieved snippets to cloud
Level 3: send raw files/full data to cloud
```

Default recommendation:

```text
Use Level 1 or Level 2.
Never send the whole memory database by default.
```

Design principle:

```text
Local = memory, privacy, identity, source of truth
Cloud = temporary reasoning boost
```

---

## 11. Recommended Tech Stack

### First version

```text
Backend: Python + FastAPI
UI: Streamlit
Local LLM runtime: Ollama
Local model: Qwen/Llama 7B or 14B
Embedding model: nomic-embed-text or BGE-style embedding model
Vector DB: Chroma
Structured DB: SQLite
Memory files: Markdown
Optional cloud model: OpenAI API
Optional web: SearxNG / Brave Search API / Tavily / browser tool
```

### Later production-ish version

```text
Backend: FastAPI
UI: React
Vector DB: Qdrant
Structured DB: Postgres
Local inference: llama.cpp / vLLM / Ollama
Secrets: local encrypted config
Observability: logs + traces + prompt history
```

---

## 12. Suggested Project Structure

```text
personal-agent/
  app/
    main.py
    router.py
    prompt_builder.py
    memory_extractor.py
    privacy_filter.py
    web_search.py
    llm_clients/
      local_ollama.py
      cloud_openai.py
  memory/
    profile.md
    preferences.md
    routines.md
    goals.md
    projects.md
    daily_logs/
      2026-07-07.md
  db/
    memories.sqlite
    chroma_db/
  scripts/
    ingest_memory.py
    rebuild_index.py
  ui/
    streamlit_app.py
  README.md
```

---

## 13. Minimal Runtime Flow

```python
def answer(user_message):
    intent = classify_intent_locally(user_message)

    memories = []
    if intent.needs_memory:
        memories = search_local_memory(user_message, top_k=8)

    web_results = []
    if intent.needs_current_info:
        web_results = search_web(user_message)

    prompt = build_prompt(
        user_message=user_message,
        memories=memories,
        web_results=web_results,
        user_style=get_user_style()
    )

    if intent.is_private_or_simple:
        response = call_local_model(prompt)
    else:
        safe_prompt = privacy_filter(prompt)
        response = call_cloud_model(safe_prompt)

    new_memories = extract_durable_memories_locally(user_message, response)
    save_memories(new_memories)

    return response
```

---

## 14. Memory Extraction Prompt

Use this after conversations:

```text
Extract durable memories from this conversation.

Only save facts that are likely useful in future.
Do not save random temporary details.
Do not save sensitive information unless explicitly requested.

Categorize as one of:
- profile
- preference
- routine
- goal
- project
- relationship
- temporary_context

Return JSON with:
- type
- content
- confidence
- source
- created_at
```

Example output:

```json
[
  {
    "type": "project",
    "content": "User is building a local-first personal AI agent with memory, RAG, web access, and optional cloud reasoning.",
    "confidence": 0.95,
    "source": "chat",
    "created_at": "2026-07-07"
  },
  {
    "type": "preference",
    "content": "User prefers crisp, practical, architecture-focused explanations.",
    "confidence": 0.85,
    "source": "chat",
    "created_at": "2026-07-07"
  }
]
```

---

## 15. Build Plan

### Phase 1: Basic local memory

```text
- Create Markdown memory files
- Build ingestion script
- Store chunks in Chroma
- Store structured facts in SQLite
- Build a simple chat CLI
```

### Phase 2: Local RAG answerer

```text
- Retrieve relevant memories
- Build prompt
- Answer with local model
- Show source memories
```

### Phase 3: Hybrid cloud reasoning

```text
- Add cloud model call
- Add privacy filter
- Send only selected context
- Compare local vs cloud answers
```

### Phase 4: Memory update loop

```text
- Extract durable memories after each chat
- Save to SQLite/Markdown
- Re-index new memories
- Add edit/delete/show-memory commands
```

### Phase 5: Web connectivity

```text
- Add web search tool
- Router decides when web is needed
- Combine local memory + web results + cloud reasoning
```

### Phase 6: UI and agent tools

```text
- Streamlit or React UI
- Add file reader/writer
- Add calendar/tasks later if desired
- Add repo/coding-agent tools later
```

---

## 16. Final Recommendation

The best design for this project is:

```text
Local memory/RAG as the source of truth
+ local 7B/14B model as router, summarizer, prompt-builder, and privacy guard
+ optional 32B local model for heavier private tasks
+ cloud model for difficult reasoning and high-quality responses
+ web search for current information
```

Avoid starting with model training.

Build the memory system first.


---

## 17. Added Goal: Local Network Server App

The agent should eventually run as a small server-like app on the local network, not only as a desktop/CLI tool.

Goal:

```text
Run the personal hybrid agent on the main PC/server
Access the chat UI from phone/tablet/laptop over local Wi-Fi/LAN
Keep memory, RAG, and private data stored locally on the main machine
Use cloud reasoning only through controlled API calls when needed
```

Recommended deployment shape:

```text
Main PC / local server
├── FastAPI backend
├── local memory DB: SQLite or Postgres
├── vector DB: Chroma first, Qdrant later
├── local model runtime: Ollama or llama.cpp
├── prompt builder / privacy filter
├── optional OpenAI API connector
├── optional web search connector
└── web UI served over LAN
        ↓
Mobile browser connects to local IP address
```

Simple first version:

```text
Backend: FastAPI
Frontend: Streamlit or simple React UI
Access: http://<local-pc-ip>:8000 or http://<local-pc-ip>:8501
Auth: local password or token
Storage: local disk only
```

Important LAN/security notes:

```text
- Bind only to LAN, not public internet, during early development.
- Add login/password before using from mobile.
- Do not expose the server directly to the internet.
- For remote access later, prefer VPN/Tailscale/WireGuard over port forwarding.
- Add HTTPS later if using outside trusted home network.
- Keep cloud API calls behind a privacy filter.
```

Updated architecture loop:

```text
Mobile browser
   ↓
Local web UI
   ↓
FastAPI agent backend
   ↓
Local memory/RAG retrieval
   ↓
Local model prepares context and privacy filter
   ↓
Optional cloud model / optional web search
   ↓
Answer returned to mobile UI
   ↓
Local memory extraction and save
```

This makes the project feel like a private ChatGPT-style app hosted at home, while keeping the memory system under local control.
