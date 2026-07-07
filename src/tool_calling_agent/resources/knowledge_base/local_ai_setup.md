# Running AI Locally – Best Practices

## Why run LLMs locally?
- Data privacy (no data leaves your infrastructure)
- No API costs
- Full control over the model
- Works offline (after initial download)
- Great for prototyping and internal tools

## Recommended Local Stack (2026)
- **Ollama**: Easiest way to run LLMs locally with GPU support
- **vLLM**: High-performance inference server (great for production)
- **LM Studio / GPT4All**: User-friendly desktop apps
- **AnythingLLM** or **PrivateGPT**: Full RAG applications out of the box

## GPU Recommendations
- 8B models: Run well on 8–12 GB VRAM (RTX 4070 / 4080 / A4000)
- 14B–32B models: Need 16–24+ GB VRAM
- Quantization: Q4_K_M or Q5_K_M offers good speed/quality trade-off

## RAG locally
Combine:
- Ollama (for LLM + embeddings)
- Chroma or LanceDB (vector database)
- LangChain or LlamaIndex (orchestration)
- Streamlit or Gradio (frontend)

This combination allows you to build powerful internal knowledge assistants without sending any data to external providers.
