# AI Agents and LangChain / LangGraph

## What is a Tool-Calling Agent?
A tool-calling agent is an LLM-powered system that can decide to use external tools (functions) to solve tasks. 
Instead of only generating text, the model can output structured tool calls.

## LangGraph
LangGraph is a library for building stateful, multi-actor applications with LLMs. 
It is especially powerful for creating reliable agent workflows with cycles, memory, and human-in-the-loop.

## ReAct Pattern
Many agents use the ReAct (Reason + Act) pattern:
1. The model reasons about the current state
2. It decides which tool to call (or to give a final answer)
3. The tool result is fed back into the conversation
4. The loop continues until the task is solved

## Tool Calling vs Function Calling
Modern LLMs (like Llama 3.1, Qwen2.5, GPT-4o) support native tool calling / function calling. 
The model outputs a structured JSON-like object describing which tool to use and with which arguments.

## When to use Agents?
- When the task requires up-to-date information
- When calculations or database lookups are needed
- When the workflow involves multiple steps and decisions
- When you want the model to use your internal tools and data

## Best Practices
- Give tools clear names and descriptions
- Use structured output / Pydantic models where possible
- Add human-in-the-loop for critical actions
- Monitor and log tool usage for debugging and safety

LangGraph makes it much easier to productionize such agents compared to the older AgentExecutor.
