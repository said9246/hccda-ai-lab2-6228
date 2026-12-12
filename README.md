# Huawei Cloud Certified Developer Associate – AI | Lab 2

## Campus Mart Customer Assistant: RAG + MCP + AI Agent

**Student name:** [Enter your name]  
**Roll number:** [Enter your roll number]  
**Class:** Morning B Class

## Project overview

This project implements a customer assistant for Campus Mart. It uses a RAG tool to retrieve store policies from `data/store_policy.txt`, an MCP server to check product stock and prices, and a tool-calling AI agent to answer customer questions using those sources. If the available tools cannot answer a question, the agent is instructed to reply exactly: `I don't know. Please ask at the customer counter.`

## Technologies

- Python 3.10+
- LangChain agent and tool interfaces
- RecursiveCharacterTextSplitter
- InMemoryVectorStore
- Ollama chat and embedding models (default)
- FastMCP / Model Context Protocol

## Features

- Policy text split into 300-character chunks with 50-character overlap.
- In-memory vector store and top-3 similarity search for policy questions.
- MCP `check_stock` tool for six products, including availability, quantity, size and price.
- AI agent connected to both `search_policy` and the MCP stock tool.
- Five assessment questions with a printed `Tools used:` line.
- No API keys stored in source files.

## Project structure

```text
supermarket_agent/
├── agent.py
├── stock_server.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env.example
├── data/
│   └── store_policy.txt
└── screenshots/
    └── README.txt
```

## Setup

Run commands from inside the `supermarket_agent` directory.

### 1. Create and activate a virtual environment

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Start Ollama and download the course models

Install Ollama if it is not already installed, then ensure the Ollama service is running. In a terminal, run:

```bash
ollama pull qwen3.5:4b
ollama pull nomic-embed-text
```

The defaults in `agent.py` use these local models. If your course environment uses different model names, set `CHAT_MODEL` and `EMBED_MODEL` to the installed names before running.

### 3. Optional: use Gemini for chat

The default configuration uses Ollama. If you have been instructed to use Gemini, configure `CHAT_PROVIDER=google_genai` and a supported Gemini model name in your environment, then set `GOOGLE_API_KEY` as an environment variable. Never put a real key in `agent.py`, `.env.example`, screenshots, or GitHub.

Windows PowerShell example (for the current terminal only):

```powershell
$env:CHAT_PROVIDER="google_genai"
$env:CHAT_MODEL="gemini-2.5-flash"
$env:GOOGLE_API_KEY="YOUR_KEY_HERE"
```

## Run the project

### Check the MCP stock server independently

```bash
python stock_server.py
```

FastMCP starts in the terminal. Press `Ctrl+C` to stop the standalone server. The agent starts its own MCP server process automatically, so do not leave a separate copy running when testing `agent.py` unless your environment specifically requires it.

### Run the complete AI agent

```bash
python agent.py
```

The program creates the RAG vector store, starts the MCP server through `MCPAdapter`, connects both tools to the agent, and runs the five assessment questions. Each result prints the question, tools used, and answer.

## Assessment test questions and expected behaviour

1. **Can I return an opened packet of biscuits?** — `search_policy`; opened food items cannot be returned.
2. **Is rice in stock, and what is its price?** — `check_stock`; rice is out of stock and costs Rs. 1,650.
3. **My order is Rs. 2,500. Is home delivery free?** — `search_policy`; delivery is not free and the fee is Rs. 150.
4. **Is milk available, and can I pay with JazzCash?** — both `search_policy` and `check_stock`; milk is available and JazzCash is accepted.
5. **Who is the owner of Campus Mart?** — no tool; exact response: `I don't know. Please ask at the customer counter.`

These are expected behaviours from the supplied lab specification. Actual model output and tool selection must be verified by running the project in the course environment.

## Screenshots required for submission

Save genuine screenshots from your own successful run in `screenshots/`. Include:

- FastMCP server startup evidence.
- Each of the five questions, its `Tools used:` line, and its answer.

Use ordered names such as `01_fastmcp.png`, `02_question_1.png`, ..., `06_question_5.png`. Do not create mock screenshots or include secrets.

## Troubleshooting

- **`connection refused`**: Start/restart Ollama and confirm it is running. Check that the configured chat and embedding models have been pulled.
- **Missing `store_policy.txt`**: Run `python agent.py` from this `supermarket_agent` directory and keep the `data` folder beside `agent.py`.
- **MCP import / adapter errors**: Reinstall the dependencies from `requirements.txt` in the active virtual environment. Confirm your installed LangChain version supports `langchain.mcp.MCPAdapter`, as used by the course starter kit.
- **Agent does not call `check_stock`**: Check the stock rule in `SYSTEM_PROMPT` and confirm `tools=[search_policy, *mcp_tools]` is present.
- **Google API authentication error**: Confirm `GOOGLE_API_KEY` is set in the current terminal session. Never paste it into source code.

## GitHub submission checklist

1. Fill in your name and roll number above.
2. Add the genuine assessment screenshots to `screenshots/`.
3. Confirm `.env` and all credentials are excluded by `.gitignore`.
4. Create a **Public** repository named `hccda-ai-lab2-ROLLNUMBER` (replace `ROLLNUMBER`).
5. Upload the contents of this folder, not the outer ZIP folder.
6. Open the public repository in a private/incognito browser window to verify access.

Do not commit API keys, tokens, `.env` files, virtual environments, or Python cache folders.
