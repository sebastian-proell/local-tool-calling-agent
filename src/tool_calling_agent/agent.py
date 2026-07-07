"""LangGraph ReAct agent wiring.

This module ties the LLM (:func:`get_llm`), the available tools
(:data:`tools.TOOLS`), and LangGraph's prebuilt ReAct agent together, and
exposes a single high-level entry point, :func:`run_agent`, that the
Streamlit UI (``app.py``) calls for every user question.

"ReAct" here refers to the reasoning-and-acting agent loop: the LLM is
repeatedly given the conversation so far and may either answer directly or
emit a tool call, which is executed, appended to the conversation, and fed
back to the LLM — until it produces a final answer with no further tool
calls.
"""

import streamlit as st
from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

from tool_calling_agent.config import LLM_MODEL, OLLAMA_HOST
from tool_calling_agent.tools import TOOLS


def get_llm() -> ChatOllama:
    """Create the ChatOllama LLM instance used for tool calling.

    Returns:
        ChatOllama: A chat model client configured to talk to the Ollama
        server at :data:`config.OLLAMA_HOST`, using the model named in
        :data:`config.LLM_MODEL`. ``temperature=0.1`` keeps tool-selection
        behavior fairly deterministic, which is desirable for a demo where
        you want to reliably reproduce specific tool choices.
    """
    return ChatOllama(
        model=LLM_MODEL,
        base_url=OLLAMA_HOST,
        temperature=0.1,
        num_predict=1024
    )


@st.cache_resource(show_spinner="Loading agent...")
def get_agent():
    """Build (or return the cached) LangGraph ReAct agent.

    Combines the LLM from :func:`get_llm` with the tool list from
    :data:`tools.TOOLS` (RAG search, SQL query, web search) into a
    LangGraph agent graph via
    :func:`~langgraph.prebuilt.create_react_agent`. The agent decides at
    runtime which tool(s), if any, to call for a given question.

    Cached via ``st.cache_resource`` so the LLM/agent is built once per app
    session instead of on every question. Click "Reload Agent" in the
    sidebar to force a rebuild (e.g. after changing :data:`config.LLM_MODEL`
    and restarting).

    Returns:
        A compiled LangGraph agent (``CompiledStateGraph``) exposing an
        ``.invoke({"messages": [...]})`` interface, as used in
        :func:`run_agent`.
    """
    llm = get_llm()
    return create_react_agent(llm, TOOLS)


def run_agent(question: str) -> tuple[str, list[dict]]:
    """Run the agent on a single user question and collect its behavior.

    This is the function ``app.py`` calls for every chat turn. It sends the
    question to the cached agent (see :func:`get_agent`), lets it run its
    full reasoning/tool-calling loop to completion, and then walks the
    resulting message history to extract two things for display: the final
    natural-language answer, and a structured trace of every tool call and
    tool result along the way (used to populate the "Tools used by the
    agent" debug expander in the UI).

    Args:
        question: The user's question, exactly as typed (or selected via
            one of the demo buttons) in the Streamlit UI.

    Returns:
        tuple[str, list[dict]]: A ``(final_answer, tool_activity)`` pair.

        ``final_answer`` is the agent's last text response. If the agent
        never produced a plain-text message (e.g. it only ever emitted tool
        calls), a fallback message is returned instead.

        ``tool_activity`` is a list of dicts describing every tool call and
        result in chronological order, each shaped as either
        ``{"type": "call", "tool": str, "arguments": dict}`` or
        ``{"type": "result", "tool": str, "result": str}``. It is empty if
        the agent didn't use any tools, or if an exception occurred before
        any messages were produced.

    Note:
        Exceptions raised while running the agent (e.g. the Ollama server
        being unreachable) are caught here and turned into an error string
        rather than propagating, so a single failed question doesn't crash
        the whole Streamlit app.
    """
    agent = get_agent()
    messages = [HumanMessage(content=question)]

    try:
        result = agent.invoke({"messages": messages})
        all_messages = result.get("messages", [])

        final_answer = "The agent was unable to generate a final answer."
        tool_activity = []

        for msg in all_messages:
            # Capture tool calls made by the agent
            if isinstance(msg, AIMessage) and msg.tool_calls:
                for tc in msg.tool_calls:
                    tool_activity.append({
                        "type": "call",
                        "tool": tc.get("name"),
                        "arguments": tc.get("args", {})
                    })

            # Capture results returned by the tools
            if isinstance(msg, ToolMessage):
                tool_activity.append({
                    "type": "result",
                    "tool": msg.name,
                    "result": msg.content
                })

            # Capture the final answer (last AIMessage without tool calls)
            if isinstance(msg, AIMessage) and not msg.tool_calls and msg.content:
                final_answer = msg.content

        return final_answer, tool_activity

    except Exception as e:
        return f"Error while running the agent: {str(e)}", []
