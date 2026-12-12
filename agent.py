"""Campus Mart assistant: RAG policy search + MCP stock tool + AI agent.

Run from this folder with: python agent.py
"""
import asyncio
import os
from pathlib import Path

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.embeddings import init_embeddings
from langchain.mcp import MCPAdapter
from langchain.messages import AIMessage, HumanMessage
from langchain.tools import tool
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

HERE = Path(__file__).resolve().parent

# Default course setup: local Ollama. To use Gemini, set the provider/model
# values below and export GOOGLE_API_KEY in your shell environment.
CHAT_MODEL = os.getenv("CHAT_MODEL", "qwen3.5:4b")
CHAT_PROVIDER = os.getenv("CHAT_PROVIDER", "ollama")
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")
EMBED_PROVIDER = os.getenv("EMBED_PROVIDER", "ollama")

# ---- RAG over the store policy --------------------------------------------
policy_path = HERE / "data" / "store_policy.txt"
if not policy_path.is_file():
    raise FileNotFoundError(
        f"Could not find {policy_path}. Run python agent.py from the "
        "supermarket_agent folder and keep the data folder beside agent.py."
    )

text = policy_path.read_text(encoding="utf-8")
chunks = RecursiveCharacterTextSplitter(
    chunk_size=300,
    chunk_overlap=50,
).split_text(text)

embeddings = init_embeddings(model=EMBED_MODEL, provider=EMBED_PROVIDER)
store = InMemoryVectorStore.from_texts(chunks, embeddings)


@tool
def search_policy(query: str) -> str:
    """Search the Campus Mart store policy for opening hours, returns, refunds,
    home delivery and fees, payment methods, loyalty points, and damaged or
    expired products. Use this tool for store-rule questions."""
    docs = store.similarity_search(query, k=3)
    if not docs:
        return "No relevant store policy was found."
    return "\n---\n".join(doc.page_content for doc in docs)


# ---- Agent instructions ---------------------------------------------------
SYSTEM_PROMPT = """You are the customer assistant of Campus Mart supermarket.
Follow these rules carefully:
- For store rules (opening hours, returns, refunds, delivery, payment methods,
  loyalty points, damaged or expired items), call search_policy.
- Whenever a customer asks whether a product is in stock, available, or asks
  its price, ALWAYS call check_stock. Do not guess stock or prices.
- If a question has multiple parts, use the appropriate tool for each part.
  For example, use both search_policy and check_stock when both policy and
  product information are requested.
- Answer only with facts returned by the tools. Do not invent information.
- If the tools do not provide enough information to answer the question,
  reply with exactly this sentence and nothing else:
  I don't know. Please ask at the customer counter.
- Keep answers concise (1-2 short sentences). Include prices in Rs.
"""

QUESTIONS = [
    "Can I return an opened packet of biscuits?",
    "Is rice in stock, and what is its price?",
    "My order is Rs. 2,500. Is home delivery free?",
    "Is milk available, and can I pay with JazzCash?",
    "Who is the owner of Campus Mart?",
]


async def ask(agent, question: str) -> None:
    result = await agent.ainvoke({"messages": [HumanMessage(content=question)]})
    tools_used = [
        call["name"]
        for message in result["messages"]
        if isinstance(message, AIMessage)
        for call in message.tool_calls
    ]
    final_message = result["messages"][-1]
    answer = getattr(final_message, "text", None) or getattr(final_message, "content", "")
    if isinstance(answer, list):
        answer = " ".join(
            part.get("text", "") if isinstance(part, dict) else str(part)
            for part in answer
        )
    print(f"\nQ: {question}")
    print(f"Tools used: {tools_used or 'none'}")
    print(f"A: {answer}")


async def main() -> None:
    if CHAT_PROVIDER == "google_genai" and not os.getenv("GOOGLE_API_KEY"):
        raise EnvironmentError(
            "CHAT_PROVIDER is google_genai, but GOOGLE_API_KEY is not set. "
            "Set it in your environment; never paste the key into this file."
        )

    print("Starting Campus Mart AI Agent...")
    print(f"Chat model: {CHAT_PROVIDER}/{CHAT_MODEL}")
    print(f"Embedding model: {EMBED_PROVIDER}/{EMBED_MODEL}")
    print("Starting FastMCP stock server through MCPAdapter...")

    async with MCPAdapter(HERE / "stock_server.py") as mcp:
        mcp_tools = await mcp.list_tools()
        agent = create_agent(
            model=init_chat_model(CHAT_MODEL, model_provider=CHAT_PROVIDER),
            tools=[search_policy, *mcp_tools],
            system_prompt=SYSTEM_PROMPT,
        )
        print("FastMCP connected. Running the five assessment questions.")
        for question in QUESTIONS:
            await ask(agent, question)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nStopped by user.")
    except Exception as exc:
        print(f"\nERROR: {exc}")
        print("Check README.md > Troubleshooting for the next steps.")
        raise
