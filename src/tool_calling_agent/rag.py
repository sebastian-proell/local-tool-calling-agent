"""RAG (Retrieval-Augmented Generation) module.

Loads the Markdown documents from the local knowledge base folder
(:data:`config.KNOWLEDGE_BASE_DIR`), splits them into overlapping chunks,
embeds them with a local Ollama embedding model, and stores the result in an
in-process Chroma vector store. The :func:`get_vectorstore` function is the
main entry point used by :func:`tools.search_knowledge_base`.

Note:
    The vector store built here is **not persisted to disk** — it lives
    only in memory for the lifetime of the cached Streamlit resource (see
    :func:`get_vectorstore`). Restarting the app re-embeds all documents
    from scratch. For a larger knowledge base you would want to persist
    Chroma to a volume instead (see the "Possible extensions" section
    in the README).
"""

from pathlib import Path
import streamlit as st
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from tool_calling_agent.config import (
    KNOWLEDGE_BASE_DIR,
    EMBEDDING_MODEL,
    OLLAMA_HOST,
    CHROMA_COLLECTION_NAME,
)


def load_knowledge_base() -> list[Document]:
    """Load every Markdown file in the knowledge base folder as a Document.

    Reads all ``*.md`` files directly under :data:`config.KNOWLEDGE_BASE_DIR`
    (non-recursively) and wraps each one's raw text in a LangChain
    :class:`~langchain_core.documents.Document`, tagging it with its
    filename as ``metadata["source"]`` so later search results can cite
    which file an answer came from.

    Debug ``print()`` statements are intentionally left in place (rather
    than using ``logging``) since Streamlit surfaces stdout in the terminal
    it was launched from, which is convenient for following along during a
    live demo.

    Returns:
        list[Document]: One Document per Markdown file found. Returns an
        empty list if :data:`config.KNOWLEDGE_BASE_DIR` does not exist or
        contains no ``.md`` files.
    """
    print(f"[DEBUG] Loading knowledge base from: {KNOWLEDGE_BASE_DIR}")
    docs = []
    if not KNOWLEDGE_BASE_DIR.exists():
        print("[DEBUG] Folder does NOT exist!")
        return docs

    for md_file in KNOWLEDGE_BASE_DIR.glob("*.md"):
        print(f"[DEBUG] Loading file: {md_file}")
        content = md_file.read_text(encoding="utf-8")
        docs.append(Document(page_content=content, metadata={"source": md_file.name}))

    print(f"[DEBUG] Loaded {len(docs)} document(s).")
    return docs


@st.cache_resource(show_spinner="Building knowledge base index...")
def get_vectorstore() -> Chroma:
    """Build (or return the cached) Chroma vector store for the knowledge base.

    Loads all knowledge base documents via :func:`load_knowledge_base`,
    splits them into ~800-character chunks with a 100-character overlap
    (so relevant passages aren't cut off at chunk boundaries), embeds each
    chunk using the configured Ollama embedding model
    (:data:`config.EMBEDDING_MODEL`), and stores everything in an
    in-memory Chroma collection.

    Cached via ``st.cache_resource`` so this (comparatively expensive)
    embedding step runs once per Streamlit session rather than on every
    single call to :func:`tools.search_knowledge_base`. Clicking
    "Reload Agent" in the sidebar clears the cache and forces a rebuild —
    useful if you've edited the knowledge base Markdown files and want the
    changes picked up without restarting the whole app.

    Returns:
        Chroma: A vector store ready for
        :meth:`~langchain_chroma.Chroma.similarity_search` queries. If no
        documents were found, a single fallback "No documents found."
        document is embedded instead, so the tool still returns a
        meaningful message rather than erroring out.
    """
    embeddings = OllamaEmbeddings(
        model=EMBEDDING_MODEL,
        base_url=OLLAMA_HOST
    )

    docs = load_knowledge_base()
    if not docs:
        docs = [Document(page_content="No documents found.", metadata={"source": "fallback"})]

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100
    )
    split_docs = text_splitter.split_documents(docs)

    vectorstore = Chroma.from_documents(
        documents=split_docs,
        embedding=embeddings,
        collection_name=CHROMA_COLLECTION_NAME
    )
    return vectorstore
