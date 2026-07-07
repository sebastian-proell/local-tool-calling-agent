"""Central configuration for the Tool-Calling Agent demo.

This module has no functions or classes — it only defines module-level
constants that are imported by the other modules (``agent.py``, ``rag.py``,
``database.py``, ``tools.py``, ``app.py``). Keeping all configuration in one
place makes it easy to tweak the demo (e.g. swap the LLM model, point to a
different knowledge base folder) without touching the application logic.

Attributes:
    PACKAGE_DIR (Path): Absolute path to this package's own directory
        (``src/tool_calling_agent``). Derived from this file's own location
        so the project can be checked out anywhere on disk.
    KNOWLEDGE_BASE_DIR (Path): Folder containing the Markdown documents that
        are embedded into the Chroma vector store for RAG (see ``rag.py``).
        Shipped as package data under ``tool_calling_agent/resources/``.
    LLM_MODEL (str): Name of the Ollama chat model used for tool calling.
        Must already be pulled in the Ollama container
        (``docker exec -it ollama ollama pull <model>``).
    EMBEDDING_MODEL (str): Name of the Ollama embedding model used to embed
        knowledge base documents and search queries for RAG.
    OLLAMA_HOST (str): Base URL of the Ollama server. Defaults to
        ``http://localhost:11434`` for local (non-Docker) runs, but is
        overridden to ``http://ollama:11434`` via the ``OLLAMA_HOST``
        environment variable when running through ``docker-compose.yml``.
    CHROMA_COLLECTION_NAME (str): Name of the Chroma collection that stores
        the embedded knowledge base chunks.
    DB_IN_MEMORY (bool): If True, the demo SQLite database lives only in
        memory and is recreated from scratch every time the app (re)starts
        or the Streamlit resource cache is cleared. If False, it is
        persisted to a local ``company.db`` file instead.
"""

from pathlib import Path
import os

# === Paths ===
# This file lives at <project_root>/src/tool_calling_agent/config.py, so the
# package directory is just its own parent — no need to walk up through the
# whole project tree.
PACKAGE_DIR = Path(__file__).resolve().parent

KNOWLEDGE_BASE_DIR = PACKAGE_DIR / "resources" / "knowledge_base"

# === Models ===
LLM_MODEL = "llama3.1:8b"           # Change to qwen2.5:7b for better tool calling
EMBEDDING_MODEL = "nomic-embed-text"

# === Ollama ===
# Read from the environment so docker-compose.yml can point this at the
# "ollama" service hostname instead of localhost.
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")

# === Chroma ===
CHROMA_COLLECTION_NAME = "company_knowledge"

# === Database ===
DB_IN_MEMORY = True   # Set to False if you want a persistent file-based DB
