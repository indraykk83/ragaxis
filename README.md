# RAGAxis - 8-Axis Architecture Advisor

A unified tool for classifying queries, generating architecture diagrams, advising on technology stacks, and answering architecture questions from a single chatbot interface.

https://medium.com/@indr1983bi/building-a-production-grade-multi-agent-rag-architecture-a-complete-blueprint-f73ce9c91807

---

## What Problem Does RAGAxis Solve?

Teams often build RAG and multi-agent systems before defining query types and routing behavior. That causes fragile workflows and inconsistent responses.

RAGAxis puts an 8-axis classifier first. Each query is classified before orchestration, retrieval, and generation decisions are made.

---

## Who Is This For?

| Audience | How RAGAxis Helps |
|---|---|
| AI / Data Architects | Design and validate multi-agent RAG architecture decisions |
| Data Engineers | Understand retrieval, chunking, and vector DB trade-offs |
| ML Engineers | Compare LLMs, orchestrators, and cost optimization strategies |
| Engineering Managers | Evaluate technology stacks for enterprise AI systems |
| Developers | Generate ready-to-build Markdown blueprints |

---

## Core Features

- 8-axis query classification (rule-based with optional LLM classification)
- Routing decisions (RAG, Direct LLM, Supervisor, Fallback)
- Rule engine with instant architecture answers
- Chatbot with conversation context and configurable LLM fallback
- PlantUML diagram generation per query
- Interactive stack advisor
- Blueprint generator (`/blueprint`) for 7-layer implementation plans

---

## Single Entry Point

```bash
python chatbot.py
```

### Chatbot Commands

| Command | What it does |
|---|---|
| `/classify` | Classify queries and generate PlantUML diagrams |
| `/blueprint` | Generate a Markdown development blueprint |
| `/stack` | Launch interactive technology stack advisor |
| `/axes` | Show the 8-axis classification framework |
| `/layers` | Show all 7 architecture layers |
| `/llms` | Show free/open-source LLM options |
| `/provider` | Show active LLM provider/model configuration |
| `/debug` | Toggle classification debug display |
| `/history` | Show conversation history |
| `/clear` | Clear conversation history |
| `/help` | Show all commands |
| `/exit` | Quit |

Any normal question is answered by rule engine first, then by configured LLM fallback.

---

## End-to-End Flow

```text
python chatbot.py
       |
       +-- /classify  --> 8-Axis Classifier --> PlantUML (output/query_NN.puml)
       |
       +-- /blueprint --> Blueprint Wizard --> blueprint/project_blueprint.md
       |
       +-- /stack     --> 7-Question Advisor --> Layer-by-layer stack recommendation
       |
       +-- Any question
              |
              +--> Rule Engine match? YES --> Instant answer
              |
              +--> NO --> Configured LLM (OpenAI-compatible API) --> Contextual answer
```

---

## Prerequisites

- Python 3.10+
- `openai` package only for LLM features (`chatbot` fallback and `main.py --llm`)

```bash
pip install -r requirements.txt
```

---

## LLM Configuration (Custom Host + Key + Model)

RAGAxis supports any OpenAI-compatible provider.

Set these environment variables:

- `LLM_BASE_URL` - provider endpoint (for example `https://api.groq.com/openai/v1`)
- `LLM_API_KEY` - provider API key
- `LLM_MODEL` - model name

### Windows (CMD)

```bash
set LLM_BASE_URL=https://your-provider.example.com/v1
set LLM_API_KEY=your_api_key_here
set LLM_MODEL=your-model-name
python chatbot.py
```

### PowerShell

```bash
$env:LLM_BASE_URL="https://your-provider.example.com/v1"
$env:LLM_API_KEY="your_api_key_here"
$env:LLM_MODEL="your-model-name"
python chatbot.py
```

### macOS/Linux

```bash
export LLM_BASE_URL=https://your-provider.example.com/v1
export LLM_API_KEY=your_api_key_here
export LLM_MODEL=your-model-name
python chatbot.py
```

### Backward Compatibility

- `OPENAI_BASE_URL`, `OPENAI_API_KEY`, `OPENAI_MODEL` are still supported.
- If no API key is set, RAGAxis falls back to local Ollama using `OLLAMA_BASE_URL` and `OLLAMA_MODEL`.

### Example: Groq

```bash
set LLM_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxx
set LLM_BASE_URL=https://api.groq.com/openai/v1
set LLM_MODEL=llama-3.1-8b-instant
python chatbot.py
```

### Example: Ollama (Local, No API Key)

```bash
ollama pull llama3.1
python chatbot.py
```

Optional:

```bash
set OLLAMA_BASE_URL=http://localhost:11434/v1
set OLLAMA_MODEL=mistral
```

---

## Classifier CLI (Non-Chatbot)

Use `main.py` to process queries and generate diagrams.

```bash
# Single query
python main.py "What is price elasticity?"

# Multiple queries as separate args
python main.py "What is price elasticity?" "Fix this Python error" "Schedule a meeting"

# Comma-separated in one string
python main.py "What is price elasticity?, Fix this Python error, Schedule a meeting"

# Interactive mode
python main.py

# LLM classifier mode (custom provider)
set LLM_API_KEY=sk-xxx...
set LLM_BASE_URL=https://your-provider.example.com/v1
set LLM_MODEL=your-model-name
python main.py --llm "Analyze quarterly revenue trends and compare by region"

# Technology stack advisor
python main.py --stack
```

If `openai` is missing or LLM variables are not set, `--llm` automatically falls back to rule-based classification.

---

## Output and Routing

Each query produces one `.puml` file in `output/`.

Color scheme:

| Color | Meaning |
|---|---|
| Cyan `#00BCD4` | Active component on the hot path |
| White `#FFFFFF` | Present but not primary |
| Light grey `#ECEFF1` | Not triggered |

Routing logic:

| Condition | Route |
|---|---|
| Domain = Out-of-scope | Fallback Handler |
| Task Execution OR Compound/Multi-turn OR Analytical | Supervisor LLM |
| Knowledge Retrieval OR Informational | RAG Pipeline |
| Everything else | Direct LLM |

---

## Viewing Diagrams

| Option | How |
|---|---|
| VS Code | Install PlantUML extension by `jebbs`, open `.puml`, press `Alt+D` |
| Online | Paste into https://www.plantuml.com/plantuml/uml |
| CLI | `java -jar plantuml.jar output/*.puml -tpng` |
| Docker | `docker run --rm -v "%cd%":/data ghcr.io/plantuml/plantuml:latest -tpng /data/output/*.puml` |

---

## Project Structure

```text
ragaxis/
|- chatbot.py             # Unified chatbot entry point
|- main.py                # Batch/CLI classifier entry point
|- classifier.py          # 8-axis classifier (LLM + rule-based fallback)
|- rule_engine.py         # Pattern-based instant answers
|- diagram_builder.py     # PlantUML generation
|- tech_stack_advisor.py  # Interactive stack questionnaire
|- blueprint_builder.py   # Blueprint generator
|- llm_config.py          # Shared LLM host/key/model config resolution
|- requirements.txt
|- output/                # Generated diagrams
|- blueprint/             # Generated markdown blueprints
```

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'openai'` | `pip install openai` |
| `python: command not found` | Use `python3` on macOS/Linux |
| LLM authentication fails | Verify `LLM_API_KEY` (or `OPENAI_API_KEY`) |
| LLM endpoint errors | Verify `LLM_BASE_URL` (or `OPENAI_BASE_URL`) |
| Chatbot says Ollama is not running | Start `ollama serve` or use a hosted provider |
| Diagrams not previewing in VS Code | Install PlantUML extension by `jebbs` |
| `output/` not created | Created automatically on first diagram generation |

---

## Example Queries

| Query | Route |
|---|---|
| "What is price elasticity?" | RAG |
| "Summarize this PDF report" | Direct LLM |
| "Analyze sales trends vs last year by region" | Supervisor |
| "Fix the error in this Python function" | Supervisor |
| "Calculate NPV for this project" | Supervisor |
| "Schedule a meeting at 3 PM" | Supervisor |
| "Predict next lottery numbers" | Fallback |
