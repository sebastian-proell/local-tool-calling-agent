"""Main Streamlit application for the Tool-Calling Agent demo.

This is the entry point started by ``docker-compose.yml`` /
``streamlit run src/tool_calling_agent/app.py``. It is a plain top-level
Streamlit script rather than a collection of functions: Streamlit reruns
this whole file from top to bottom on every user interaction (button click,
chat input, etc.), using ``st.session_state`` to carry data across reruns
where needed.

Note:
    This file is executed directly by Streamlit (not imported as
    ``tool_calling_agent.app``), so it deliberately uses absolute imports
    (``from tool_calling_agent.agent import ...``) rather than relative
    imports (``from .agent import ...``) — relative imports only work when
    a module is imported as part of its package, which is not the case for
    the script Streamlit runs directly. The same reasoning applies to the
    intra-package imports in ``agent.py``, ``rag.py``, ``tools.py``, and
    ``database.py``.

Layout of this file, top to bottom:
    1. Page config + title.
    2. Sidebar: model info, debug toggle, and a button to force-rebuild the
       cached agent/vectorstore/database (see the ``st.cache_resource``
       usage in ``agent.py``, ``rag.py``, and ``database.py``).
    3. Three "canned" demo question buttons, one per tool, to make live
       demos easy and repeatable.
    4. A free-text chat input.
    5. Handling of whichever question was submitted (canned or free-text):
       runs the agent (``agent.run_agent``) and renders the answer, plus an
       optional "debug" expander showing every tool call/result.

No application data is persisted anywhere; refreshing the browser tab
starts a new, empty conversation.
"""

import streamlit as st

from tool_calling_agent.agent import run_agent
from tool_calling_agent.config import LLM_MODEL


# --- Page setup ---
st.set_page_config(
    page_title="Tool-Calling Agent Demo",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Tool-Calling Agent with LangChain & LangGraph")
st.markdown("**Local RAG • Structured Database • Web Search** — running on GPU via Ollama")

# --- Sidebar: settings + cache control ---
with st.sidebar:
    st.header("Settings")
    st.info(f"**LLM Model:** {LLM_MODEL}")
    show_debug = st.checkbox("Show tool usage (Debug Mode)", value=True)

    if st.button("Reload Agent"):
        # Clears every @st.cache_resource-cached value app-wide: the LLM
        # agent (agent.get_agent), the knowledge base vector store
        # (rag.get_vectorstore), and the demo database (database.get_db).
        # Use this after editing knowledge base files, config.py, or the
        # tool definitions, so the next question picks up the changes
        # instead of reusing stale cached objects.
        st.cache_resource.clear()
        st.rerun()

# --- Demo questions ---
# Three buttons, one per tool, so a live demo can reliably trigger each
# tool type with a single click instead of relying on free-text phrasing.
st.subheader("Try these questions:")

col1, col2, col3 = st.columns(3)
with col1:
    if st.button("RAG Example - What is the key challenge of the AgentFlow project?"):
        st.session_state.question = "What is the key challenge of the AgentFlow project?"
with col2:
    if st.button("Database Example - How many students attended the RAG tutor session in May 2026?"):
        st.session_state.question = "How many students attended the RAG tutor session in May 2026?"
with col3:
    if st.button("Multi-Tool Example - What is the key challenge of the AgentFlow project and how many students attended the LangChain Tool Calling tutor session?"):
        st.session_state.question = "What is the key challenge of the AgentFlow project and how many students attended the LangChain Tool Calling tutor session?"

# Free-text chat input, always available alongside the canned buttons above.
prompt = st.chat_input("Ask a question that may require RAG, Database, or Web Search...")

# A canned demo button click stores its question in session_state (since
# Streamlit reruns the script on every click); if one is pending, it takes
# priority over an empty chat_input and is consumed (deleted) immediately
# so it doesn't get re-asked on the next unrelated rerun.
if "question" in st.session_state:
    prompt = st.session_state.question
    del st.session_state.question

# --- Handle the current question (canned or free-text) ---
if prompt:
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Agent is thinking and selecting tools..."):
            answer, tool_activity = run_agent(prompt)

        # Render the answer outside the spinner block
        st.markdown(answer)

        # Optional debug view: shows every tool the agent called, with what
        # arguments, and what each tool returned — this is what makes tool
        # *selection* visible to an audience during a live demo.
        if show_debug and tool_activity:
            with st.expander("🔧 Tools used by the agent", expanded=False):
                for item in tool_activity:
                    if item.get("type") == "call":
                        st.markdown(f"**→ Tool Call:** `{item.get('tool')}`")
                        st.json(item.get("arguments", {}))
                    elif item.get("type") == "result":
                        st.markdown(f"**← Tool Result:** `{item.get('tool')}`")
                        st.code(str(item.get("result", "")), language="text")

st.divider()
st.caption("Runs fully locally with Ollama")
