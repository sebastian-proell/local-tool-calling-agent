# AI Agents and Tool Calling

AI Agents are systems that can plan, use tools, and take actions to achieve goals. Unlike simple chatbots, agents can decide which tools to call based on the user's request.

Key concepts:
- Tool Calling / Function Calling: The LLM outputs a structured call to a tool instead of just text.
- ReAct Pattern: Reason + Act loop.
- LangGraph: A framework for building stateful, controllable agent workflows.
- RAG (Retrieval-Augmented Generation): Combining retrieval from a knowledge base with generation.

Popular frameworks include LangChain, LangGraph, CrewAI, and AutoGen.

In production, agents often combine multiple tools: web search, databases, APIs, and internal knowledge bases.
