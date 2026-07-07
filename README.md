# 🤖 Local Tool-Calling Agent with RAG + Database + Web Search

Example project for a modern LLM agent that autonomously chooses between three different tool types:

- **Local RAG** (internal knowledge base)
- **Structured database queries** (SQL)
- **External web search**

Runs entirely locally via [Ollama](https://ollama.com/) (no API key needed), orchestrated with LangChain/LangGraph and a Streamlit frontend.

---

## ✅ What's included

**Three useful tools:**

1. **`search_knowledge_base`** – RAG over local Markdown documents (Chroma + Ollama embeddings `nomic-embed-text`)
2. **`query_database`** – Safe SELECT queries against a demo SQLite database (employees, projects, tutor_sessions)
3. **`web_search`** – DuckDuckGo web search (external tool)

Fully dockerized, runs CPU-only or with optional GPU acceleration for Ollama.

---

## 📁 Project structure

```
local-tool-calling-agent/
├── docker-compose.yml
├── docker-compose.gpu.yml
├── Dockerfile
├── .dockerignore
├── .gitignore
├── README.md
├── requirements.txt
└── src/
    └── tool_calling_agent/       # Python package (a real package with __init__.py)
        ├── __init__.py
        ├── app.py                # Streamlit UI (entry point)
        ├── agent.py               # LangGraph ReAct agent
        ├── tools.py               # Tool definitions (RAG, DB, web)
        ├── rag.py                  # Chroma vector store
        ├── database.py             # SQLite demo database
        ├── config.py               # Central configuration
        └── resources/knowledge_base/   # Package data (RAG knowledge base)
            ├── ai_agents_overview.md
            ├── ai_agents_langchain.md
            ├── company_projects.md
            ├── data_engineering_tools.md
            └── local_ai_setup.md
```

The modules import each other via absolute package imports
(`from tool_calling_agent.config import ...`), not relative imports —
`app.py` is run directly by Streamlit as a script rather than imported as
part of the package, so relative imports wouldn't work there.

---

## 🖥️ Requirements

- Docker + Docker Compose
- For GPU acceleration (optional, but noticeably faster): NVIDIA Container Toolkit + at least 8–10 GB VRAM

Also runs **without a GPU/NVIDIA Container Toolkit** – Ollama supports CPU inference, just noticeably slower at token generation.

---

## 🚀 Quickstart

**CPU-only (default, works everywhere):**

```bash
cd local-tool-calling-agent
docker compose up -d --build

# Pull the models (if not already done)
docker exec -it ollama ollama pull llama3.1:8b
docker exec -it ollama ollama pull nomic-embed-text  # for RAG embeddings

# Open the app
http://localhost:8501
```

**With GPU (requires the NVIDIA Container Toolkit):**

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build
```

Tip for CPU-only use: if `llama3.1:8b` is too slow, switch to a smaller model in `src/tool_calling_agent/config.py` (e.g. `llama3.2:3b`) and pull it as well.

---

## 🎬 Demo scenarios

**Demo 1 – RAG tool (internal knowledge)**
- Question: *"What is the AgentFlow project, who leads it and what is the budget?"*
- The agent should pick `search_knowledge_base`

**Demo 2 – Database tool (structured data)**
- Question: *"List all tutor_sessions in May 2026 with topic and number of students."*
- The agent writes a SELECT query → uses `query_database`

**Demo 3 – Web search tool (external information)**
- Question: *"What are the latest developments in LangGraph?"*
- The agent uses `web_search`

**Multi-tool example:**
- *"Who leads the TutorAssist AI project, and how many students attended the most recent RAG tutor session?"*
  → The agent likely combines **two tools** (RAG + DB)

The **debug mode** in the sidebar shows live which tool the agent chose and with which arguments.

---

## ⚠️ Known limitations (intentionally kept simple)

This project is meant as a learning/demo example, not production-ready code. In particular:

- `query_database` only guards against destructive statements via a simple keyword blacklist (`insert`/`update`/`delete`/`drop`) – it's not a complete read-only sandbox (e.g. it doesn't defend against `;`-separated multi-statements or `ATTACH`/`PRAGMA`).
- The demo database is rebuilt and cached (`st.cache_resource`) when the agent starts; persistent storage isn't needed here.

---

## Possible extensions

- Add more local documents
- Persistent Chroma storage (via a volume)
- Better text-to-SQL logic (instead of plain SELECT input)
- Memory across multiple turns (LangGraph checkpointer)

---

## License

[MIT](LICENSE) – free to use, modify, and share for teaching, learning, or anything else.

---

## Development workflow

This repo follows a lightweight GitHub Flow:

- `main` is always deployable; direct commits to `main` are avoided once the repo is shared.
- New work happens on short-lived branches named `feature/...`, `fix/...`, or `docs/...`.
- Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `docs:`, `chore:`).
- Branches are merged back into `main` via a Pull Request (even for solo projects — it keeps a reviewable history).
- Releases are marked with annotated tags (`v0.1.0`, `v0.2.0`, ...).
