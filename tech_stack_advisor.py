"""
tech_stack_advisor.py

Interactive technology stack advisor.
Asks 7 questions about deployment, budget, sensitivity, and scale,
then recommends a full technology stack mapped to every architecture layer.
Includes free / open-source LLM options for every tier.
"""

# ─────────────────────────────────────────────────────────────────────────────
# Question definitions
# ─────────────────────────────────────────────────────────────────────────────
QUESTIONS = [
    {
        "id":      "cloud",
        "text":    "1. Where will this system be deployed?",
        "options": {
            "1": "AWS",
            "2": "Azure",
            "3": "GCP",
            "4": "Databricks",
            "5": "On-premise / Private cloud",
            "6": "Undecided / Hybrid",
        },
    },
    {
        "id":      "budget",
        "text":    "2. What is your LLM budget preference?",
        "options": {
            "1": "Free / Open-source only",
            "2": "Prefer free but open to paid APIs",
            "3": "Enterprise (paid APIs are fine)",
        },
    },
    {
        "id":      "sensitivity",
        "text":    "3. Can query data leave your organisation (e.g. sent to OpenAI / Anthropic)?",
        "options": {
            "1": "Yes — public / non-sensitive data only",
            "2": "Partial — some data is internal, needs care",
            "3": "No  — all data must stay on-premise or private cloud",
        },
    },
    {
        "id":      "scale",
        "text":    "4. Expected query volume?",
        "options": {
            "1": "Low    — < 1,000 queries / day  (prototype / small team)",
            "2": "Medium — 1K–100K queries / day  (departmental tool)",
            "3": "High   — > 100K queries / day   (enterprise / production)",
        },
    },
    {
        "id":      "domain",
        "text":    "5. Primary use-case domain?",
        "options": {
            "1": "Data Quality / Analytics",
            "2": "Business Intelligence / Pricing",
            "3": "Customer Support / Operations",
            "4": "Code / Developer tooling",
            "5": "Finance / HR / Internal knowledge base",
            "6": "General enterprise assistant",
        },
    },
    {
        "id":      "agents",
        "text":    "6. Do you need multi-agent orchestration (Supervisor + specialist agents)?",
        "options": {
            "1": "Yes — complex multi-step workflows needed",
            "2": "Maybe — single agent for now, may grow",
            "3": "No  — simple RAG or direct LLM is enough",
        },
    },
    {
        "id":      "existing_stack",
        "text":    "7. What is your primary programming language / existing stack?",
        "options": {
            "1": "Python",
            "2": "Java / Kotlin",
            "3": "JavaScript / TypeScript (Node.js)",
            "4": "Mixed / No preference",
        },
    },
]


# ─────────────────────────────────────────────────────────────────────────────
# Technology catalogue
# ─────────────────────────────────────────────────────────────────────────────
FREE_LLMS = """
┌─────────────────────────────────────────────────────────────────────────────┐
│              FREE / OPEN-SOURCE LLM OPTIONS                                 │
├────────────────┬──────────────────────────────┬────────────────────────────┤
│ Model          │ Best For                     │ How to Run                 │
├────────────────┼──────────────────────────────┼────────────────────────────┤
│ Llama 3.1 8B   │ General purpose, instruction │ Ollama · vLLM · HuggingFace│
│ Llama 3.1 70B  │ Complex reasoning, analysis  │ vLLM · Together AI (free)  │
│ Mistral 7B     │ Fast, efficient, multilingual │ Ollama · LM Studio        │
│ Mixtral 8x7B   │ MoE — strong reasoning       │ Ollama · vLLM              │
│ Phi-3 Mini     │ Lightweight, edge / local    │ Ollama · LM Studio         │
│ Phi-3 Medium   │ Balanced performance/size    │ Ollama · vLLM              │
│ Gemma 2 9B     │ Google, strong QA            │ Ollama · HuggingFace       │
│ Qwen2.5 7B     │ Code + multilingual          │ Ollama · vLLM              │
│ DeepSeek-R1    │ Reasoning / code             │ Ollama · HuggingFace       │
│ Nomic Embed    │ Embeddings only              │ Ollama (nomic-embed-text)  │
└────────────────┴──────────────────────────────┴────────────────────────────┘

Quickest way to get started locally (free, no API key):
  1. Install Ollama:  https://ollama.com
  2. Pull a model:    ollama pull llama3.1
  3. Use in Python:
       from openai import OpenAI
       client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
       # ↑ Ollama is OpenAI API-compatible — works with --llm flag in this tool
"""


# ─────────────────────────────────────────────────────────────────────────────
# Stack recommender
# ─────────────────────────────────────────────────────────────────────────────
def _recommend(answers: dict) -> dict:
    """
    Build a layer-by-layer technology recommendation based on questionnaire answers.
    Returns a dict: layer_name → list of (tool, reason, cost_tier)
    """
    cloud      = answers["cloud"]
    budget     = answers["budget"]
    sensitive  = answers["sensitivity"]
    scale      = answers["scale"]
    agents     = answers["agents"]
    lang       = answers["existing_stack"]

    # ── Helpers ──────────────────────────────────────────────────────────────
    free_only  = budget == "1"
    on_prem    = sensitive == "3" or cloud == "5"
    enterprise = budget == "3"

    # ── L0 — Classifier ──────────────────────────────────────────────────────
    l0 = []
    l0.append(("Rule-based (built-in)",     "Zero dependencies, instant, works offline", "Free"))
    if not on_prem:
        l0.append(("GPT-4o-mini (OpenAI)",  "Highest accuracy, JSON mode", "Paid ~$0.0001/query"))
    l0.append(("Ollama + Llama 3.1",        "Accurate, fully local, no API key",         "Free"))
    l0.append(("Zero-shot via Mistral 7B",  "Local, good instruction following",         "Free"))

    # ── L1 — Input Processing ────────────────────────────────────────────────
    l1 = [
        ("Microsoft Presidio",  "PII detection & anonymisation, best-in-class OSS",  "Free"),
        ("spaCy NER",           "PII detection via named entity recognition",         "Free"),
        ("NeMo Guardrails",     "NVIDIA, programmable guardrails DSL",                "Free"),
        ("Guardrails AI",       "Python-native, schema + content validation",         "Free"),
        ("tiktoken",            "Token counting for optimizer (OpenAI library)",      "Free"),
        ("Redis",               "Rate limiter — in-memory, fast TTL-based counters",  "Free/Cloud"),
    ]
    if cloud == "2":
        l1.append(("Azure Content Safety", "Managed guardrails, PII, NSFW detection", "Paid"))
    if cloud == "1":
        l1.append(("AWS Comprehend",       "Managed PII detection",                   "Paid"))

    # ── L2 — Routing ─────────────────────────────────────────────────────────
    l2 = [
        ("LangChain Router",    "Rule + LLM-based routing, Python-native",      "Free"),
        ("LangGraph",           "Graph-based routing with state management",     "Free"),
        ("Custom Python",       "Lightweight, no framework dependency",          "Free"),
    ]

    # ── L3 — Retrieval / Vector Store ────────────────────────────────────────
    l3_vectordb = []
    if on_prem or free_only:
        l3_vectordb += [
            ("Chroma",      "In-process, zero setup, ideal for local dev",       "Free"),
            ("Qdrant",      "Production-grade, self-hosted, fast",                "Free"),
            ("FAISS",       "Meta library, pure Python, no server needed",        "Free"),
            ("pgvector",    "PostgreSQL extension — no extra infra if using PG",  "Free"),
            ("Weaviate",    "Self-hosted community edition",                      "Free"),
        ]
    else:
        l3_vectordb += [
            ("Pinecone",    "Managed, serverless, best SaaS option",              "Free tier + Paid"),
            ("Weaviate Cloud","Managed Weaviate",                                 "Free tier + Paid"),
            ("Qdrant Cloud","Managed Qdrant",                                     "Free tier + Paid"),
        ]
        if cloud == "2":
            l3_vectordb.append(("Azure AI Search", "Native Azure vector search", "Paid"))
        if cloud == "1":
            l3_vectordb.append(("OpenSearch",      "AWS managed vector search",  "Paid"))

    l3_embed = [
        ("nomic-embed-text (Ollama)",   "Best free local embedding model",         "Free"),
        ("sentence-transformers / BGE", "HuggingFace, strong multilingual support","Free"),
        ("all-MiniLM-L6-v2",           "Fast, lightweight, good baseline",         "Free"),
    ]
    if not on_prem:
        l3_embed.append(("text-embedding-3-small (OpenAI)", "High quality, cheap", "Paid"))
        l3_embed.append(("Cohere Embed v3",                 "Strong multilingual", "Free tier + Paid"))

    l3_rerank = [
        ("cross-encoder/ms-marco-MiniLM-L-6-v2 (HuggingFace)", "Free, strong re-ranker", "Free"),
        ("Cohere Rerank",                                        "Managed, easy API",      "Free tier"),
    ]

    # ── L4 — Generation LLM ──────────────────────────────────────────────────
    l4 = []
    l4.append(("Ollama (Llama 3.1 / Mistral / Phi-3)", "100% local, no data leaves org, no cost", "Free"))
    l4.append(("vLLM",                                 "High-throughput local LLM serving",       "Free"))
    l4.append(("LM Studio",                            "GUI-based local model management",         "Free"))
    if not on_prem:
        if not free_only:
            l4.append(("GPT-4o / GPT-4o-mini (OpenAI)",   "Best quality, reliable",              "Paid"))
            l4.append(("Claude 3.5 Haiku (Anthropic)",     "Fast, cheap, strong reasoning",       "Paid"))
            l4.append(("Gemini 1.5 Flash (Google)",        "Fast, good for structured output",    "Paid"))
        l4.append(("Together AI",    "Free tier for Llama 3 / Mistral via API", "Free tier + Paid"))
        l4.append(("Groq",           "Fastest free API for Llama / Mixtral",    "Free tier"))
        l4.append(("HuggingFace Inference API", "Free tier for many open models","Free tier"))
    if cloud == "2":
        l4.append(("Azure OpenAI",   "Enterprise GPT-4o with private endpoint",  "Paid"))
    if cloud == "1":
        l4.append(("AWS Bedrock",    "Managed Claude / Llama / Titan",           "Paid"))
    if cloud == "3":
        l4.append(("Vertex AI",      "Managed Gemini + Claude on GCP",           "Paid"))
    if cloud == "4":
        l4.append(("Databricks DBRX","Managed OSS LLM on Databricks",            "Paid"))

    # ── L5 — Orchestration ───────────────────────────────────────────────────
    l5 = []
    if agents in ["1", "2"]:
        l5 += [
            ("LangGraph",          "Best for multi-agent state machines, Python",  "Free"),
            ("CrewAI",             "Role-based agents, easy to define crews",       "Free"),
            ("AutoGen (Microsoft)","Conversational multi-agent framework",          "Free"),
            ("Semantic Kernel",    "Microsoft, C# + Python, MCP-native",            "Free"),
        ]
    l5.append(("MCP SDK (Anthropic)", "Standard tool/context protocol between agents", "Free"))
    l5.append(("LangChain Agents",    "Wide tool ecosystem, easy to get started",      "Free"))
    if scale == "3":
        l5.append(("Temporal",        "Durable workflow orchestration for long tasks", "Free/Cloud"))
        l5.append(("Celery + Redis",  "Async task queuing for agent jobs",             "Free"))

    # ── L6 — Response Control ────────────────────────────────────────────────
    l6 = [
        ("Guardrails AI",     "Output validation + schema enforcement",    "Free"),
        ("NeMo Guardrails",   "NVIDIA, topic & tone guardrails",           "Free"),
        ("LangChain Output Parsers", "Structured output from LLM",         "Free"),
        ("Microsoft Presidio","PII scrubbing from LLM output",             "Free"),
        ("Pydantic",          "Typed response models / validation",         "Free"),
    ]

    # ── L7 — Observability ───────────────────────────────────────────────────
    l7 = [
        ("LangSmith",         "LangChain tracing, evals, prompt management","Free tier"),
        ("MLflow",            "Experiment tracking, prompt versioning",     "Free"),
        ("OpenTelemetry",     "Distributed tracing standard",               "Free"),
        ("Prometheus + Grafana","Metrics dashboards",                       "Free"),
        ("Helicone",          "LLM-specific observability, cost tracking",  "Free tier"),
        ("RAGAS",             "RAG evaluation framework (faithfulness, relevance)", "Free"),
        ("Arize Phoenix",     "LLM observability + RAG evaluation",         "Free"),
    ]
    if cloud == "2":
        l7.append(("Azure Monitor",     "Native Azure logging + alerts",         "Paid"))
    if cloud == "1":
        l7.append(("AWS CloudWatch",    "Native AWS logging",                    "Paid"))
    if cloud == "4":
        l7.append(("Databricks MLflow", "MLflow natively integrated",            "Included"))

    return {
        "L0 — Classifier":          l0,
        "L1 — Input Processing":    l1,
        "L2 — Routing":             l2,
        "L3 — Vector DB":           l3_vectordb,
        "L3 — Embedding Model":     l3_embed,
        "L3 — Re-Ranker":           l3_rerank,
        "L4 — LLM (Generation)":    l4,
        "L5 — Orchestration":       l5,
        "L6 — Response Control":    l6,
        "L7 — Observability":       l7,
    }


# ─────────────────────────────────────────────────────────────────────────────
# Questionnaire runner
# ─────────────────────────────────────────────────────────────────────────────
def _ask(question: dict) -> str:
    print()
    print(f"  {question['text']}")
    for key, label in question["options"].items():
        print(f"    {key}) {label}")
    while True:
        try:
            ans = input("  Your choice: ").strip()
        except (EOFError, KeyboardInterrupt):
            ans = list(question["options"].keys())[0]
        if ans in question["options"]:
            return ans
        print(f"  Please enter one of: {', '.join(question['options'].keys())}")


def _print_stack(stack: dict):
    sep = "─" * 72
    print()
    print("=" * 72)
    print("  TECHNOLOGY STACK RECOMMENDATION")
    print("=" * 72)
    for layer, tools in stack.items():
        print()
        print(f"  {layer}")
        print(f"  {sep[:len(layer)+2]}")
        for tool, reason, cost in tools:
            print(f"    • {tool:<42} [{cost}]")
            print(f"      {reason}")
    print()
    print("=" * 72)
    print(FREE_LLMS)


def _print_quick_start(answers: dict):
    on_prem = answers["sensitivity"] == "3" or answers["cloud"] == "5"
    print()
    print("=" * 72)
    print("  QUICKEST FREE LOCAL STACK TO GET STARTED")
    print("=" * 72)
    print("""
  1. Install Ollama (runs LLM + embeddings locally, free, no API key)
       https://ollama.com
       ollama pull llama3.1          # LLM
       ollama pull nomic-embed-text  # Embeddings

  2. Install Python dependencies
       pip install langchain langgraph chromadb sentence-transformers
       pip install ragas presidio-analyzer presidio-anonymizer
       pip install spacy && python -m spacy download en_core_web_sm

  3. Run this classifier with local LLM
       # Ollama exposes OpenAI-compatible API at localhost:11434
       set OPENAI_API_KEY=ollama
       python main.py --llm "your query"

  4. Vector store — Chroma (zero setup, in-process)
       pip install chromadb

  5. Observability — LangSmith (free tier)
       pip install langsmith
       set LANGCHAIN_API_KEY=your_key
       set LANGCHAIN_TRACING_V2=true
""")
    if not on_prem:
        print("  Upgrade path (when ready for cloud):")
        print("    LLM      : Groq (free tier, fastest) → groq.com")
        print("    LLM      : Together AI (free tier)   → together.ai")
        print("    Vector DB: Pinecone free tier         → pinecone.io")
        print("    Guardrails: Guardrails AI             → guardrailsai.com")
    print()
    print("=" * 72)


# ─────────────────────────────────────────────────────────────────────────────
# Public entry point
# ─────────────────────────────────────────────────────────────────────────────
def run_advisor():
    print()
    print("=" * 72)
    print("  TECHNOLOGY STACK ADVISOR")
    print("  Answer 7 questions to get a full layer-by-layer stack recommendation.")
    print("=" * 72)

    answers = {}
    for q in QUESTIONS:
        choice = _ask(q)
        answers[q["id"]] = choice
        print(f"  ✓ {q['options'][choice]}")

    stack = _recommend(answers)
    _print_stack(stack)
    _print_quick_start(answers)


if __name__ == "__main__":
    run_advisor()
