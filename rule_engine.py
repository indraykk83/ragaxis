"""
rule_engine.py

Pattern-based rule engine. Answers known queries instantly without hitting an LLM.
Returns None when no confident match is found — triggering the LLM fallback.
"""

import re
from dataclasses import dataclass


@dataclass
class Rule:
    patterns:  list[str]   # regex patterns (case-insensitive)
    response:  str
    priority:  int = 0     # higher = checked first


# ─────────────────────────────────────────────────────────────────────────────
# Rule definitions
# ─────────────────────────────────────────────────────────────────────────────
RULES: list[Rule] = [

    # ── Greetings ─────────────────────────────────────────────────────────────
    Rule(
        patterns=["^(hi|hello|hey|howdy|good morning|good afternoon|good evening)[!.,]?$"],
        response=(
            "Hello! I'm your Enterprise AI Architecture Advisor.\n\n"
            "I can help you with:\n"
            "  • Understanding the 8-axis query classification framework\n"
            "  • Explaining each of the 7 architecture layers\n"
            "  • Recommending technology stacks\n"
            "  • Answering questions about RAG, agents, MCP, LLMs, and more\n\n"
            "Type your question or run  /help  to see all commands."
        ),
        priority=10,
    ),

    # ── Help ──────────────────────────────────────────────────────────────────
    Rule(
        patterns=["^/help$", r"^what can you do\??$", r"^help\??$"],
        response=(
            "Available commands:\n"
            "  /help       Show this help\n"
            "  /axes       Show the 8-axis classification framework\n"
            "  /layers     Show all 7 architecture layers\n"
            "  /llms       Show free / open-source LLM options\n"
            "  /stack      Launch the technology stack advisor\n"
            "  /classify   Classify queries → generate PlantUML diagrams\n"
            "  /blueprint  Generate a Markdown development blueprint file\n"
            "  /debug      Toggle classification display on/off\n"
            "  /history    Show conversation history\n"
            "  /clear      Clear conversation history\n"
            "  /exit       Quit the chatbot\n\n"
            "Topics I can answer without an LLM:\n"
            "  8-axis framework · 7 layers · RAG types · orchestrators · vector DBs\n"
            "  architecture pillars · cost calculator · cost optimisation · chunking\n"
            "  hallucination · data sensitivity · routing logic · MCP · free LLMs\n\n"
            "Or just ask anything — I'll answer from the rule engine or Llama 3.1 fallback."
        ),
        priority=10,
    ),

    # ── 8 Axes ────────────────────────────────────────────────────────────────
    Rule(
        patterns=[r"(what|show|list|explain).*(8.axis|eight.axis|axes)", r"^/axes$"],
        response=(
            "The 8-Axis Query Classification Framework:\n\n"
            "  1. Intent           — Informational | Transactional | Analytical | Conversational | Clarification\n"
            "  2. Complexity       — Simple | Compound | Multi-turn\n"
            "  3. Domain           — Business | Technical/IT | Finance | HR | Ops | General | Out-of-scope\n"
            "  4. Interaction Type — Knowledge Retrieval 🧠 | Transformation 🔄 | Analysis 🧮 | Task Execution 🛠️\n"
            "  5. Sentiment        — Neutral | Positive | Negative\n"
            "  6. Urgency          — Urgent | Routine\n"
            "  7. Input Format     — Text 📝 | Document 📄 | Multimodal 🖼️\n"
            "  8. Data Sensitivity — Public 🔓 | Internal 🔒 | Confidential 🔐\n\n"
            "Every query is classified across all 8 axes before any LLM is called.\n"
            "The classification object drives routing, retrieval, generation, and response decisions."
        ),
        priority=9,
    ),

    # ── 7 Layers ──────────────────────────────────────────────────────────────
    Rule(
        patterns=[r"(what|show|list|explain).*(layer|layers)", r"^/layers$",
                  r"(architecture|layers).*(overview|summary)"],
        response=(
            "The 7 Architecture Layers:\n\n"
            "  L0 — 8-Axis Classifier    Foundation — classifies every query before anything else\n"
            "  L1 — Input Processing     PII filter, rate limiter, guardrails, token optimizer, prompt templates\n"
            "  L2 — Routing              Sends query to RAG / Direct LLM / Supervisor / Fallback\n"
            "  L3 — Retrieval Quality    Embedding, chunking, Top-K, re-ranker, context window, cache\n"
            "  L4 — Generation Quality   Temperature, Top-K/P, hallucination mitigation, citations, confidence\n"
            "  L5 — Orchestration        Supervisor LLM, MCP, tool registry, memory, specialist agents\n"
            "  L6 — Response Control     Formatter, output guardrails, length control, escalation, fallback\n"
            "  L7 — Observability        Audit logger, cost tracker, RAGAS eval, A/B testing, feedback loop"
        ),
        priority=9,
    ),

    # ── RAG ───────────────────────────────────────────────────────────────────
    Rule(
        patterns=[r"what is rag\??", r"explain rag", r"how does rag work"],
        response=(
            "RAG — Retrieval-Augmented Generation:\n\n"
            "Instead of relying solely on the LLM's training data, RAG retrieves relevant documents\n"
            "from a vector store at query time and injects them into the LLM prompt.\n\n"
            "Flow:\n"
            "  Query → Embed query → Search vector DB → Retrieve Top-K chunks\n"
            "  → Re-rank → Pack into context window → LLM generates grounded answer\n\n"
            "Benefits:\n"
            "  • Answers are grounded in your actual data (reduces hallucination)\n"
            "  • No need to retrain the LLM when your data changes\n"
            "  • Sources can be cited with every answer\n\n"
            "In this architecture RAG is Layer 3 (Retrieval Quality)."
        ),
        priority=8,
    ),

    # ── MCP ───────────────────────────────────────────────────────────────────
    Rule(
        patterns=[r"what is mcp\??", r"model context protocol", r"explain mcp"],
        response=(
            "MCP — Model Context Protocol:\n\n"
            "An open standard (by Anthropic) that defines how AI agents share context\n"
            "and invoke tools in a consistent, typed way.\n\n"
            "Without MCP: every agent-tool pair is a bespoke integration.\n"
            "With MCP:    all agents use the same protocol to call any registered tool.\n\n"
            "MCP handles:\n"
            "  • Context packaging (query + history + metadata)\n"
            "  • Typed tool invocation (structured parameters)\n"
            "  • Structured response parsing\n\n"
            "In this architecture MCP sits in Layer 5 (Orchestration) as the connective tissue\n"
            "between the Supervisor LLM and the Tool Registry."
        ),
        priority=8,
    ),

    # ── Hallucination ─────────────────────────────────────────────────────────
    Rule(
        patterns=[r"hallucination", r"how.*(prevent|reduce|avoid).*(hallu|wrong answer|made up)"],
        response=(
            "Hallucination Mitigation Strategies (Layer 4):\n\n"
            "  1. Grounding       — Always base answers on retrieved chunks (RAG), not LLM memory\n"
            "  2. Citations       — Attach source references to every answer so users can verify\n"
            "  3. Temperature=0   — Low temperature forces the model to stay close to the prompt\n"
            "  4. Self-consistency — Run the query N times, take the most common answer\n"
            "  5. Confidence Scorer — Flag low-confidence answers before they reach the user\n"
            "  6. Fallback Strategy — If confidence is below threshold, return 'I don't know'\n"
            "  7. Output Guardrails — Post-generation check for factual inconsistencies\n\n"
            "The most effective single strategy: use RAG + citations."
        ),
        priority=8,
    ),

    # ── Chunking ──────────────────────────────────────────────────────────────
    Rule(
        patterns=[r"chunk(ing)?", r"chunk size", r"how.*(split|divide).*document"],
        response=(
            "Chunking Strategy (Layer 3):\n\n"
            "Chunking splits documents into pieces before embedding them in the vector store.\n\n"
            "Recommended sizes by query type:\n"
            "  Simple queries    → 256–512 tokens,  Top-K = 3\n"
            "  Analytical queries → 512–1024 tokens, Top-K = 7–10\n"
            "  Document queries  → Sliding window with 10–20% overlap\n\n"
            "Key rules:\n"
            "  • Always include 10–20% overlap to avoid cutting mid-concept\n"
            "  • Smaller chunks = more precise retrieval\n"
            "  • Larger chunks = more context per retrieved piece\n"
            "  • The Re-Ranker reorders retrieved chunks by true semantic relevance after retrieval"
        ),
        priority=8,
    ),

    # ── Free LLMs ─────────────────────────────────────────────────────────────
    Rule(
        patterns=[r"^/llms$", r"free.*(llm|model|ai)", r"open.?source.*(llm|model)",
                  r"(llm|model).*(free|open.?source|local)", r"ollama"],
        response=(
            "Free / Open-Source LLMs (no API key needed):\n\n"
            "  Model              Size    Best For                  Run Via\n"
            "  ─────────────────────────────────────────────────────────────\n"
            "  Llama 3.1 8B       8B      General purpose           Ollama\n"
            "  Llama 3.1 70B      70B     Complex reasoning         vLLM / Groq (free)\n"
            "  Mistral 7B         7B      Fast, multilingual        Ollama\n"
            "  Mixtral 8x7B       47B     Strong MoE reasoning      Ollama / vLLM\n"
            "  Phi-3 Mini         3.8B    Lightweight / edge        Ollama\n"
            "  Gemma 2 9B         9B      Google, strong QA         Ollama\n"
            "  Qwen2.5 7B         7B      Code + multilingual       Ollama\n"
            "  DeepSeek-R1        7B–70B  Reasoning / code          Ollama\n\n"
            "Free hosted APIs (no self-hosting needed):\n"
            "  • Groq   → groq.com       (fastest free API)\n"
            "  • Together AI → together.ai (free tier)\n"
            "  • HuggingFace Inference API\n\n"
            "Quickest start:\n"
            "  1. Install Ollama: https://ollama.com\n"
            "  2. ollama pull llama3.1\n"
            "  3. It's OpenAI API-compatible at http://localhost:11434/v1"
        ),
        priority=8,
    ),

    # ── Routing logic ─────────────────────────────────────────────────────────
    Rule(
        patterns=[r"how.*(routing|route).*(work|decide|logic)", r"what.*route.*query"],
        response=(
            "Routing Logic (Layer 2):\n\n"
            "  Condition                                    → Route\n"
            "  ─────────────────────────────────────────────────────\n"
            "  Domain = Out-of-scope                        → Fallback Handler\n"
            "  Interaction Type = Task Execution            → Supervisor LLM\n"
            "  Complexity = Compound or Multi-turn          → Supervisor LLM\n"
            "  Intent = Analytical                          → Supervisor LLM\n"
            "  Interaction Type = Knowledge Retrieval       → RAG Pipeline\n"
            "  Intent = Informational                       → RAG Pipeline\n"
            "  Everything else                              → Direct LLM\n\n"
            "The routing decision is made entirely from the 8-axis classification object.\n"
            "No query reaches an LLM before classification completes."
        ),
        priority=8,
    ),

    # ── Supervisor LLM ────────────────────────────────────────────────────────
    Rule(
        patterns=[r"supervisor.*(llm|agent)", r"what.*supervisor", r"when.*supervisor"],
        response=(
            "Supervisor LLM (Layer 5):\n\n"
            "The Supervisor is a coordinator — it does NOT answer the query directly.\n"
            "It decomposes complex queries and delegates to specialist agents.\n\n"
            "Triggered when:\n"
            "  • Query requires multiple steps (Compound / Multi-turn)\n"
            "  • Query requires a system action (Task Execution)\n"
            "  • Query requires deep reasoning (Analytical intent)\n\n"
            "What it does:\n"
            "  1. Decomposes the query into sub-tasks\n"
            "  2. Selects the right agent (Analysis / Task / Code / Domain)\n"
            "  3. Passes context via MCP\n"
            "  4. Aggregates results from multiple agents\n"
            "  5. Hands off the final context to Layer 4 for generation"
        ),
        priority=8,
    ),

    # ── Data Sensitivity ──────────────────────────────────────────────────────
    Rule(
        patterns=[r"data.sensitivity", r"pii", r"confidential.*(data|query)",
                  r"how.*(handle|protect).*(sensitive|private|pii)"],
        response=(
            "Data Sensitivity Handling:\n\n"
            "  Level         Where Applied         Controls Triggered\n"
            "  ──────────────────────────────────────────────────────\n"
            "  Public 🔓     RAG / Direct LLM      None\n"
            "  Internal 🔒   Supervisor            Audit Log, PII Filter\n"
            "  Confidential 🔐 Secure Channel      PII Filter, Audit Log, Encryption,\n"
            "                                      Isolated vector namespace,\n"
            "                                      On-prem LLM only\n\n"
            "PII Detection tools (all free / OSS):\n"
            "  • Microsoft Presidio — best-in-class NER-based PII detection\n"
            "  • spaCy NER          — named entity recognition\n\n"
            "PII is filtered at both Layer 1 (input) and Layer 6 (output)."
        ),
        priority=8,
    ),

    # ── No Answer / Fallback behaviour ────────────────────────────────────────
    Rule(
        patterns=[r"what.*(happen|do).*(no answer|not know|don.t know|no match|no result)",
                  r"what if.*(no answer|can.t answer|unknown)",
                  r"fallback.*(behav|strateg|logic)",
                  r"how.*(handle|deal).*(unknown|unanswer|no match)"],
        response=(
            "No-Answer / Fallback Behaviour:\n\n"
            "When a query cannot be answered, RAGAxis cascades through 3 levels:\n\n"
            "  Level 1 — Rule Engine miss\n"
            "    → No regex rule matched → pass to LLM fallback\n\n"
            "  Level 2 — LLM fallback miss\n"
            "    → LLM confidence below threshold OR domain = Out-of-scope\n"
            "    → Return a transparent 'I don't know' with a suggestion to rephrase\n"
            "    → NEVER hallucinate — silence is better than a wrong answer\n\n"
            "  Level 3 — LLM unavailable (Ollama not running / no API key)\n"
            "    → Return a structured error explaining:\n"
            "        • Why the LLM is unavailable\n"
            "        • How to fix it (ollama serve / set API key)\n"
            "        • What rule-based commands still work (/axes /layers /llms etc.)\n\n"
            "  The Fallback Handler (Layer 2) also fires when:\n"
            "    • Data Sensitivity = Confidential but no on-prem LLM is configured\n"
            "    • Rate limit exceeded (Layer 1 Rate Limiter)\n"
            "    • Output guardrail violation detected (Layer 6)"
        ),
        priority=8,
    ),

    # ── RAG Types ─────────────────────────────────────────────────────────────
    Rule(
        patterns=[r"type.*(rag|retrieval)", r"(naive|advanced|modular|agentic|graph|hybrid).*(rag)",
                  r"rag.*(type|variant|approach|pattern)", r"different.*rag"],
        response=(
            "Types of RAG:\n\n"
            "  Type            When to Use                        Key Characteristic\n"
            "  ─────────────────────────────────────────────────────────────────────\n"
            "  Naive RAG       Simple Q&A, low complexity          Embed → Retrieve → Generate\n"
            "                                                      No re-ranking, no iteration\n\n"
            "  Advanced RAG    Production Q&A, precision matters   + Query rewriting\n"
            "                                                      + Re-ranking (cross-encoder)\n"
            "                                                      + HyDE (hypothetical doc)\n\n"
            "  Modular RAG     Custom pipelines, plug-and-play     Swap any component independently\n"
            "                                                      (retriever, ranker, generator)\n\n"
            "  Agentic RAG     Multi-step reasoning, tool use      Agent decides when/what to retrieve\n"
            "                                                      Can call APIs mid-generation\n\n"
            "  Graph RAG       Relational / knowledge graph data   Traverses entity relationships\n"
            "                                                      Microsoft GraphRAG, LlamaIndex KG\n\n"
            "  Hybrid RAG      Mixed structured + unstructured     Combines dense (vector) + sparse\n"
            "                                                      (BM25 keyword) retrieval\n\n"
            "RAGAxis routing uses:\n"
            "  Naive/Advanced  → for Simple + Knowledge Retrieval queries\n"
            "  Agentic         → for Task Execution + Compound/Multi-turn queries"
        ),
        priority=8,
    ),

    # ── Orchestrator Types ────────────────────────────────────────────────────
    Rule(
        patterns=[r"type.*(orchestrat|orchestrator)", r"(langgraph|crewai|autogen|haystack|dspy)",
                  r"orchestrat.*(tool|framework|option|compare)",
                  r"which.*(orchestrat|framework).*(use|choose|pick|recommend)"],
        response=(
            "Orchestrator Types — Comparison:\n\n"
            "  Framework      Model         Best For                       License\n"
            "  ──────────────────────────────────────────────────────────────────\n"
            "  LangGraph      Graph/DAG     Complex stateful workflows      MIT\n"
            "                               Multi-step agents, cycles,\n"
            "                               human-in-the-loop\n\n"
            "  CrewAI         Role-based    Multi-agent teams               MIT\n"
            "                               Agents with personas & goals\n\n"
            "  AutoGen        Conversation  Autonomous agent dialogue       MIT\n"
            "  (Microsoft)    multi-agent   Code generation + execution\n\n"
            "  Haystack       Pipeline      Production RAG pipelines         Apache 2\n"
            "  (deepset)                    Document processing at scale\n\n"
            "  DSPy           Optimisation  LLM program compilation         MIT\n"
            "  (Stanford)                   Automatic prompt optimisation\n\n"
            "  LlamaIndex     RAG-native    Document indexing + agents      MIT\n"
            "                               Built-in RAG pipeline support\n\n"
            "Recommendation by use case:\n"
            "  Stateful multi-step agents   → LangGraph\n"
            "  Team of specialised agents   → CrewAI\n"
            "  Code-executing agents        → AutoGen\n"
            "  Document-heavy RAG           → Haystack or LlamaIndex\n"
            "  Prompt/pipeline optimisation → DSPy"
        ),
        priority=8,
    ),

    # ── Vector DB Types ───────────────────────────────────────────────────────
    Rule(
        patterns=[r"type.*(vector.db|vector database|vector store)",
                  r"(chroma|qdrant|faiss|pinecone|weaviate|milvus|pgvector).*(compare|vs|difference)",
                  r"which.*(vector.db|vector database).*(use|choose|pick|recommend)",
                  r"vector.*(db|database|store).*(option|compare|type)"],
        response=(
            "Vector Database Comparison:\n\n"
            "  DB           Deployment    Best For                  Cost      Notes\n"
            "  ─────────────────────────────────────────────────────────────────────\n"
            "  FAISS        Local only    Prototyping, batch search  Free      No persistence,\n"
            "               (in-memory)                                        no server needed\n\n"
            "  Chroma       Local / self  Dev + small production     Free OSS  Easy to embed,\n"
            "               hosted        single-node                           Python-native\n\n"
            "  Qdrant       Self / cloud  Production, filtering      Free OSS  Best filtering\n"
            "                             high precision             + paid     payload support\n\n"
            "  Weaviate     Self / cloud  Hybrid search (vector      Free OSS  Built-in BM25\n"
            "                             + keyword + graph)         + paid     + GraphQL API\n\n"
            "  Milvus       Self / cloud  Billion-scale enterprise   Free OSS  Highest throughput\n"
            "                             very high volume           + paid     at scale\n\n"
            "  pgvector     Existing PG   Already on PostgreSQL      Free OSS  No new infra if\n"
            "               instance      low-medium scale                      you have Postgres\n\n"
            "  Pinecone     Cloud only    Managed, no-ops teams      Paid       Easiest SaaS option\n\n"
            "Recommendation by stage:\n"
            "  Prototype    → FAISS or Chroma\n"
            "  Production   → Qdrant (balanced) or Milvus (scale)\n"
            "  Already on Postgres → pgvector\n"
            "  Hybrid search needed → Weaviate"
        ),
        priority=8,
    ),

    # ── Architecture Pillars ──────────────────────────────────────────────────
    Rule(
        patterns=[r"(architecture|well.architected).*(pillar|principle)",
                  r"(scalab|perform|securit|reliab|operational|cost).*(pillar|principle|architecture)",
                  r"pillar.*(ai|rag|architecture)", r"well.architected"],
        response=(
            "Architecture Pillars for Enterprise AI Systems:\n\n"
            "  ┌─────────────────────────────────────────────────────────────────────┐\n"
            "  │  1. SCALABILITY                                                      │\n"
            "  │  • Horizontal pod autoscaling (HPA) on inference services            │\n"
            "  │  • Vector DB sharding (Milvus / Qdrant clustering)                   │\n"
            "  │  • Async query processing with task queues (Celery / RQ)             │\n"
            "  │  • Read replicas for vector stores under high read load              │\n"
            "  ├─────────────────────────────────────────────────────────────────────┤\n"
            "  │  2. PERFORMANCE                                                      │\n"
            "  │  • Semantic cache (GPTCache / Redis) — skip LLM on repeated queries  │\n"
            "  │  • Re-ranker only on top-N candidates, not full corpus               │\n"
            "  │  • Quantised models (GGUF 4-bit) — 4× less RAM, <5% quality drop    │\n"
            "  │  • Streaming responses (token-by-token) for perceived speed          │\n"
            "  ├─────────────────────────────────────────────────────────────────────┤\n"
            "  │  3. SECURITY                                                         │\n"
            "  │  • PII scrubbing at L1 (input) and L6 (output) via Presidio          │\n"
            "  │  • Isolated vector namespaces per tenant / sensitivity level         │\n"
            "  │  • On-prem LLM (Ollama / vLLM) for Confidential data                │\n"
            "  │  • NeMo Guardrails — prompt injection & jailbreak prevention         │\n"
            "  │  • mTLS between microservices; secrets in Vault / AWS Secrets Mgr   │\n"
            "  ├─────────────────────────────────────────────────────────────────────┤\n"
            "  │  4. RELIABILITY                                                      │\n"
            "  │  • Circuit breaker on LLM calls (fallback to rule engine)            │\n"
            "  │  • Confidence scorer — return 'I don't know' below threshold         │\n"
            "  │  • Multi-region vector store replication                             │\n"
            "  │  • Health checks + readiness probes on all inference services        │\n"
            "  ├─────────────────────────────────────────────────────────────────────┤\n"
            "  │  5. OPERATIONAL EXCELLENCE                                           │\n"
            "  │  • RAGAS eval pipeline — automated quality scoring per release       │\n"
            "  │  • LangSmith / Arize — full LLM trace observability                  │\n"
            "  │  • A/B testing framework for prompt / model experiments              │\n"
            "  │  • Feedback loop — user thumbs up/down feeds re-ranking model        │\n"
            "  ├─────────────────────────────────────────────────────────────────────┤\n"
            "  │  6. COST                                                             │\n"
            "  │  • Route Simple queries to small/cheap models (Phi-3 Mini)           │\n"
            "  │  • Semantic cache absorbs 30-60% of repeated queries                 │\n"
            "  │  • Use free Groq API (500K tokens/day) before paid APIs              │\n"
            "  │  • Quantised local models for internal/non-sensitive workloads       │\n"
            "  └─────────────────────────────────────────────────────────────────────┘\n\n"
            "Run  /blueprint  to generate a full development-ready Markdown file."
        ),
        priority=8,
    ),

    # ── Cost Calculator ───────────────────────────────────────────────────────
    Rule(
        patterns=[r"cost.*(calculat|estimat|how much|price|budget)",
                  r"how much.*(cost|spend|charge)", r"token.*(cost|price|estimat)",
                  r"monthly.*(cost|spend|budget).*ai"],
        response=(
            "Cost Estimator — Monthly Token Spend:\n\n"
            "  Assumptions: average query = 500 input tokens + 300 output tokens = 800 tokens\n\n"
            "  Volume            Tokens/Month    GPT-4o Mini    Llama 3.1 (Groq)  Ollama (local)\n"
            "  ─────────────────────────────────────────────────────────────────────────────────\n"
            "  1K queries/day    24M tokens       ~$3.60/mo      FREE (within tier) FREE\n"
            "  10K queries/day   240M tokens      ~$36/mo        ~$10/mo            FREE\n"
            "  100K queries/day  2.4B tokens      ~$360/mo       ~$100/mo           Hardware cost\n"
            "  1M queries/day    24B tokens       ~$3,600/mo     ~$1,000/mo         Cluster cost\n\n"
            "  Pricing reference (May 2026, approximate):\n"
            "    GPT-4o Mini   $0.15 / 1M input tokens  +  $0.60 / 1M output tokens\n"
            "    GPT-4o        $5.00 / 1M input tokens  +  $15.00 / 1M output tokens\n"
            "    Groq Free     500K tokens/day FREE → then ~$0.05 / 1M tokens\n"
            "    Ollama        $0 API cost — hardware + electricity only\n\n"
            "  Cost Reduction Levers:\n"
            "    1. Semantic cache         → absorbs 30–60% of repeated queries → biggest saving\n"
            "    2. Smart routing          → send Simple queries to Phi-3 Mini (10× cheaper)\n"
            "    3. Quantised models       → 4-bit GGUF = 4× less GPU memory at <5% quality loss\n"
            "    4. Prompt compression     → LLMLingua compresses prompts 3–5× before sending\n"
            "    5. Batch processing       → group non-urgent queries for off-peak processing\n\n"
            "  Run  /blueprint  to generate a development file with cost layer implementation."
        ),
        priority=8,
    ),

    # ── Cost Optimisation ─────────────────────────────────────────────────────
    Rule(
        patterns=[r"cost.*(optim|reduc|sav|efficien)",
                  r"(reduc|lower|cut|minimis|minimize).*(cost|spend|bill)",
                  r"how.*(save|cut).*(money|cost|token)", r"token.*(optim|reduc|sav)"],
        response=(
            "Cost Optimisation Strategies:\n\n"
            "  Strategy              Saving    How\n"
            "  ──────────────────────────────────────────────────────────────────────\n"
            "  Semantic Cache        30–60%    Store embeddings of past queries;\n"
            "                                  return cached answer on similarity hit\n"
            "                                  Tools: GPTCache, Redis + FAISS\n\n"
            "  Complexity Routing    20–40%    Send Simple queries to small cheap models\n"
            "                                  (Phi-3 Mini, Gemma 2B) instead of GPT-4o\n"
            "                                  This is axis 2 (Complexity) driving cost\n\n"
            "  Prompt Compression    30–50%    Compress long prompts before sending\n"
            "                                  Tools: LLMLingua, Selective Context\n\n"
            "  Quantisation          60–75%    4-bit GGUF models run on consumer GPU\n"
            "  (local LLMs)                    <5% quality drop, 4× less VRAM needed\n"
            "                                  Tools: llama.cpp, Ollama (auto-quantises)\n\n"
            "  Batching              15–25%    Group non-urgent queries; process in bulk\n"
            "                                  during off-peak hours\n\n"
            "  Free Tier First       100%      Groq free: 500K tokens/day\n"
            "                                  HuggingFace Inference API free tier\n"
            "                                  Before paying anything\n\n"
            "  Chunk Size Tuning     5–15%     Right-sized chunks reduce context window\n"
            "                                  usage → fewer tokens per LLM call\n\n"
            "  Highest ROI combo: Semantic Cache + Complexity Routing → 50–70% reduction"
        ),
        priority=8,
    ),

    # ── Scalability Pillar ────────────────────────────────────────────────────
    Rule(
        patterns=[r"(how|what).*(scal|scale).*(rag|ai|system|architecture)",
                  r"scalab(ility|le).*(strateg|approach|pattern|design)"],
        response=(
            "Scalability Patterns for Multi-Agent RAG:\n\n"
            "  Component             Scaling Pattern\n"
            "  ─────────────────────────────────────────────────────────\n"
            "  Inference (LLM)       Horizontal pod autoscaling (K8s HPA)\n"
            "                        vLLM — batches multiple requests to one GPU\n"
            "                        Ray Serve — distributed inference cluster\n\n"
            "  Vector Store          Qdrant / Milvus distributed mode (sharding)\n"
            "                        Read replicas for high-read workloads\n"
            "                        Separate namespaces per tenant\n\n"
            "  Embedding Service     GPU-accelerated batch embedding\n"
            "                        Cache embeddings for repeated documents\n\n"
            "  Orchestration         Stateless agents behind load balancer\n"
            "                        LangGraph with Redis state store\n\n"
            "  Query Queue           Async task queue (Celery + Redis / RabbitMQ)\n"
            "                        Priority lanes: Urgent vs Routine (axis 6)\n\n"
            "  Bottleneck to watch   Re-Ranker — runs a cross-encoder on every candidate\n"
            "                        → limit to Top-20 candidates before re-ranking"
        ),
        priority=7,
    ),

    # ── Security Pillar ───────────────────────────────────────────────────────
    Rule(
        patterns=[r"(security|secure).*(rag|ai|llm|system|architecture|strateg)",
                  r"how.*(secur).*(enterprise|production|system)",
                  r"(prompt injection|jailbreak|guardrail)"],
        response=(
            "Security Architecture for Enterprise RAG:\n\n"
            "  Threat                Where Mitigated    Tool\n"
            "  ─────────────────────────────────────────────────────────────\n"
            "  PII in queries        L1 Input           Microsoft Presidio\n"
            "  PII in responses      L6 Output          Microsoft Presidio\n"
            "  Prompt injection      L1 + L6            NeMo Guardrails\n"
            "  Jailbreak             L1 + L6            NeMo Guardrails, LlamaGuard\n"
            "  Data leakage          L3 Retrieval        Namespace isolation per sensitivity\n"
            "  Unauthorised access   L0 + L2            Auth check before routing\n"
            "  Secret exposure       All layers         Vault / AWS Secrets Manager\n"
            "  Service comms         All microservices  mTLS between services\n\n"
            "  Confidential data rule:\n"
            "    If Data Sensitivity = Confidential → LLM MUST be on-prem (Ollama / vLLM)\n"
            "    Data must NEVER leave your network\n\n"
            "  Recommended OSS security stack:\n"
            "    Presidio (PII) + NeMo Guardrails (injection) + LlamaGuard (content safety)"
        ),
        priority=7,
    ),

    # ── Reliability Pillar ────────────────────────────────────────────────────
    Rule(
        patterns=[r"reliab(ility|le).*(rag|ai|system|strateg)",
                  r"(circuit.breaker|fallback|retry|resilience).*(ai|llm|rag)",
                  r"how.*(reliab|resilien).*(ai|system)"],
        response=(
            "Reliability Patterns for Multi-Agent RAG:\n\n"
            "  Pattern               Implementation\n"
            "  ──────────────────────────────────────────────────────────────\n"
            "  Circuit Breaker       On LLM call failure → immediately route to rule engine\n"
            "                        Don't queue 1000 requests against a broken LLM\n\n"
            "  Confidence Scoring    Post-generation: score answer confidence\n"
            "                        Below threshold → return 'I don't know'\n"
            "                        Never hallucinate to appear helpful\n\n"
            "  Graceful Degradation  LLM down → rule engine still works\n"
            "                        Rule engine down → LLM still works\n"
            "                        Each layer is independently fallback-able\n\n"
            "  Health Checks         Readiness probes on all inference services\n"
            "                        Liveness probes on vector store connections\n\n"
            "  Multi-region Replicas Vector store replicated across availability zones\n\n"
            "  Idempotent Agents     Agents that can be safely retried on failure\n"
            "                        Use LangGraph checkpointing for long workflows\n\n"
            "  SLO targets (production baselines):\n"
            "    P50 latency  < 800ms  |  P99 latency < 3s  |  Availability > 99.9%"
        ),
        priority=7,
    ),

    # ── Operational Excellence ────────────────────────────────────────────────
    Rule(
        patterns=[r"operational.*(excellen|observab|monitor)",
                  r"(observab|monitor|trac|eval).*(rag|llm|ai|system)",
                  r"(ragas|langsmith|arize|eval).*(setup|use|work)",
                  r"how.*(monitor|observ|evaluat).*(ai|llm|rag)"],
        response=(
            "Operational Excellence — Observability Stack:\n\n"
            "  What to Measure        Tool (Free/OSS)         What it Gives You\n"
            "  ─────────────────────────────────────────────────────────────────\n"
            "  Answer quality         RAGAS                   Faithfulness, relevance, recall\n"
            "                                                 Automated eval per release\n\n"
            "  LLM traces             LangSmith (free tier)   Full prompt/response trace\n"
            "                         Arize Phoenix (OSS)     Token counts, latency, errors\n\n"
            "  Cost tracking          L7 Cost Tracker         Per-query token spend\n"
            "                         (custom in this arch)   Spend by domain / agent\n\n"
            "  Retrieval quality      Ragas + custom metrics  Context precision / recall\n"
            "                                                 Re-ranker hit rate\n\n"
            "  User feedback          Thumbs up/down (L7)     Feeds into re-ranking model\n"
            "                                                 Identifies weak retrieval\n\n"
            "  A/B testing            LangSmith experiments   Compare prompts / models\n"
            "                                                 Rollout new model safely\n\n"
            "  Infrastructure         Prometheus + Grafana     Latency, error rate, throughput\n\n"
            "  Minimum viable observability stack:\n"
            "    RAGAS (quality) + LangSmith (traces) + Prometheus (infra)"
        ),
        priority=7,
    ),
]


# ─────────────────────────────────────────────────────────────────────────────
# Matching logic
# ─────────────────────────────────────────────────────────────────────────────
def match(query: str) -> str | None:
    """
    Try to match the query against all rules.
    Returns the response string if matched, otherwise None (→ LLM fallback).
    """
    q = query.strip().lower()
    scored: list[tuple[int, str]] = []

    for rule in RULES:
        for pattern in rule.patterns:
            if re.search(pattern, q, re.IGNORECASE):
                scored.append((rule.priority, rule.response))
                break  # one match per rule is enough

    if not scored:
        return None

    # Return highest-priority match
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[0][1]
