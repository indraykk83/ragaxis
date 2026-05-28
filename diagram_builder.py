"""
diagram_builder.py
Generates a tailored PlantUML diagram for a query based on its 8-axis classification.
Active components are highlighted in cyan; inactive components are greyed out.
"""

# ─────────────────────────────────────────────────────────────────────────────
# Colour constants
# ─────────────────────────────────────────────────────────────────────────────
ACTIVE   = "#00BCD4"   # Cyan  — triggered / on the hot path
DEFAULT  = "#FFFFFF"   # White — present but not primary for this query
INACTIVE = "#ECEFF1"   # Grey  — not triggered for this query


# ─────────────────────────────────────────────────────────────────────────────
# Routing logic
# ─────────────────────────────────────────────────────────────────────────────
def _route(c: dict) -> str:
    if c["domain"] == "Out-of-scope":
        return "fallback"
    if (
        c["interaction_type"] == "Task Execution"
        or c["complexity"] in ["Compound", "Multi-turn"]
        or c["intent"] == "Analytical"
    ):
        return "supervisor"
    if c["interaction_type"] == "Knowledge Retrieval" or c["intent"] == "Informational":
        return "rag"
    return "direct"


def _primary_agent(domain: str) -> str:
    """Return the alias of the agent most relevant for this domain."""
    return {
        "Technical/IT":          "A3",   # Code Agent
        "Finance":               "A4",   # Domain Agent
        "HR":                    "A4",
        "Operations/Support":    "A4",
        "Business/Pricing/Sales":"A1",   # Analysis Agent
    }.get(domain, "A1")


# ─────────────────────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────────────────────
def build_puml(query: str, c: dict, index: int = 1) -> str:
    """Return a PlantUML string tailored to the classification `c`."""

    route = _route(c)

    # ── Layer 1 colours ─────────────────────────────────────────────────────
    pii = ACTIVE   if c["data_sensitivity"] in ["Internal", "Confidential"] else INACTIVE
    rl  = ACTIVE   if c["urgency"] == "Urgent"                               else DEFAULT
    gr  = ACTIVE   if c["sentiment"] == "Negative" or c["domain"] == "Out-of-scope" else DEFAULT
    to  = ACTIVE   if c["complexity"] in ["Compound", "Multi-turn"] or c["input_format"] == "Document" else DEFAULT
    ptm = ACTIVE   # Prompt Template Manager always fires

    # ── Layer 2 colours ─────────────────────────────────────────────────────
    rag_c = ACTIVE   if route == "rag"        else INACTIVE
    dl_c  = ACTIVE   if route == "direct"     else DEFAULT
    sup_c = ACTIVE   if route == "supervisor" else INACTIVE
    fb_c  = ACTIVE   if route == "fallback"   else INACTIVE

    # ── Layer 3 colours ─────────────────────────────────────────────────────
    l3 = ACTIVE if route == "rag" else INACTIVE

    # ── Layer 4 colours ─────────────────────────────────────────────────────
    hal  = ACTIVE if c["data_sensitivity"] == "Confidential"           else DEFAULT
    cite = ACTIVE if route == "rag"                                    else DEFAULT

    # ── Layer 5 colours ─────────────────────────────────────────────────────
    mcp = ACTIVE if route == "supervisor" else INACTIVE
    tr  = ACTIVE if route == "supervisor" and c["interaction_type"] == "Task Execution" else INACTIVE
    mm  = ACTIVE if route == "supervisor" and c["complexity"] == "Multi-turn" else DEFAULT

    pa = _primary_agent(c["domain"]) if route == "supervisor" else None
    a1 = ACTIVE if pa == "A1" else (DEFAULT if route == "supervisor" else INACTIVE)
    a2 = ACTIVE if pa == "A2" else (DEFAULT if route == "supervisor" else INACTIVE)
    a3 = ACTIVE if pa == "A3" else (DEFAULT if route == "supervisor" else INACTIVE)
    a4 = ACTIVE if pa == "A4" else (DEFAULT if route == "supervisor" else INACTIVE)

    # ── Layer 6 colours ─────────────────────────────────────────────────────
    esc = ACTIVE if c["sentiment"] == "Negative" and c["urgency"] == "Urgent" else DEFAULT
    fst = ACTIVE if route == "fallback"                                        else DEFAULT

    # ── Layer 7 colours ─────────────────────────────────────────────────────
    al = ACTIVE if c["data_sensitivity"] in ["Internal", "Confidential"] else DEFAULT

    # ── Title ────────────────────────────────────────────────────────────────
    short_q = (query[:55] + "...") if len(query) > 55 else query
    title_line = (
        f'Query #{index}: {short_q}\\n'
        f'<size:10>Route: {route.upper()}  |  '
        f'Intent: {c["intent"]}  |  '
        f'Complexity: {c["complexity"]}  |  '
        f'Sensitivity: {c["data_sensitivity"]}</size>'
    )

    # ── Build PUML ───────────────────────────────────────────────────────────
    lines = []
    a = lines.append

    a("@startuml")
    a("!theme blueprint")
    a("top to bottom direction")
    a("")
    a("skinparam BackgroundColor white")
    a("skinparam Shadowing false")
    a("skinparam RoundCorner 12")
    a("skinparam DefaultFontName Segoe UI")
    a("skinparam DefaultFontSize 11")
    a("skinparam ArrowThickness 2")
    a("skinparam ArrowColor #1565C0")
    a("skinparam PackageStyle rectangle")
    a("skinparam PackageBorderThickness 2")
    a("skinparam PackageBorderColor #37474F")
    a("skinparam ComponentBackgroundColor white")
    a("skinparam ComponentBorderColor #455A64")
    a("skinparam ComponentBorderThickness 1.5")
    a("skinparam ComponentFontColor #212121")
    a("skinparam PackageFontStyle bold")
    a("")
    a(f'title "{title_line}"')
    a("")
    a("actor USER")

    # Layer 0 — always show actual classification values
    a("")
    a("'==== LAYER 0 ====")
    a('package "Layer 0 — 8-Axis Classifier  [FOUNDATION]" as L0 #FFC107 {')
    a("  together {")
    a(f'    component "Intent\\n{c["intent"]}" as INT #FFD54F')
    a(f'    component "Complexity\\n{c["complexity"]}" as COMP #FFD54F')
    a(f'    component "Domain\\n{c["domain"]}" as DOM #FFD54F')
    a(f'    component "Interaction Type\\n{c["interaction_type"]}" as IT #FFD54F')
    a("  }")
    a("  together {")
    a(f'    component "Sentiment\\n{c["sentiment"]}" as SENT #FFD54F')
    a(f'    component "Urgency\\n{c["urgency"]}" as URG #FFD54F')
    a(f'    component "Input Format\\n{c["input_format"]}" as IFMT #FFD54F')
    a(f'    component "Data Sensitivity\\n{c["data_sensitivity"]}" as DS #FFD54F')
    a("  }")
    a("}")

    # Layer 1
    a("")
    a("'==== LAYER 1 ====")
    a('package "Layer 1 — Input Processing" as L1 #4CAF50 {')
    a("  together {")
    a(f'    component "PII Filter" as PII {pii}')
    a(f'    component "Rate Limiter" as RL {rl}')
    a(f'    component "Input Guardrails" as GR {gr}')
    a(f'    component "Token Optimizer" as TO {to}')
    a(f'    component "Prompt Template Manager" as PTM {ptm}')
    a("  }")
    a("}")

    # Layer 2
    a("")
    a("'==== LAYER 2 ====")
    a('package "Layer 2 — Routing" as L2 #2196F3 {')
    a('  component "Route Decision" as RT')
    a("  together {")
    a(f'    component "RAG Pipeline" as RAG {rag_c}')
    a(f'    component "Direct LLM" as DL {dl_c}')
    a(f'    component "Supervisor LLM" as SUP {sup_c}')
    a(f'    component "Fallback Handler" as FB {fb_c}')
    a("  }")
    a("}")

    # Layer 3
    a("")
    a("'==== LAYER 3 ====")
    a('package "Layer 3 — Retrieval Quality" as L3 #FF9800 {')
    a("  together {")
    a(f'    component "Embedding Model" as EM {l3}')
    a(f'    component "Chunking Strategy" as CS {l3}')
    a(f'    component "Top-K Retrieval" as CR {l3}')
    a(f'    component "Re-Ranker" as RR {l3}')
    a(f'    component "Context Window Manager" as CW {l3}')
    a(f'    component "Cache" as CH {l3}')
    a("  }")
    a("}")

    # Layer 4
    a("")
    a("'==== LAYER 4 ====")
    a('package "Layer 4 — Generation Quality" as L4 #9C27B0 {')
    a("  together {")
    a(f'    component "Temperature Control" as TMP {DEFAULT}')
    a(f'    component "Top-K / Top-P" as TK {DEFAULT}')
    a(f'    component "Hallucination Mitigation" as HAL {hal}')
    a(f'    component "Citation / Grounding" as CITE {cite}')
    a(f'    component "Confidence Scorer" as CONF {DEFAULT}')
    a("  }")
    a("}")

    # Layer 5
    a("")
    a("'==== LAYER 5 ====")
    a('package "Layer 5 — Orchestration" as L5 #E91E63 {')
    a("  together {")
    a(f'    component "MCP" as MCP {mcp}')
    a(f'    component "Tool Registry" as TR {tr}')
    a(f'    component "Memory Manager" as MM {mm}')
    a("  }")
    a("  together {")
    a(f'    component "Analysis Agent" as A1 {a1}')
    a(f'    component "Task Agent" as A2 {a2}')
    a(f'    component "Code Agent" as A3 {a3}')
    a(f'    component "Domain Agent" as A4 {a4}')
    a("  }")
    a("}")

    # Layer 6
    a("")
    a("'==== LAYER 6 ====")
    a('package "Layer 6 — Response Control" as L6 #3F51B5 {')
    a("  together {")
    a(f'    component "Response Formatter" as RF {DEFAULT}')
    a(f'    component "Output Guardrails" as OG {DEFAULT}')
    a(f'    component "Response Length Control" as RLC {DEFAULT}')
    a(f'    component "Escalation Handler" as ESC {esc}')
    a(f'    component "Fallback Strategy" as FST {fst}')
    a("  }")
    a("}")

    # Layer 7
    a("")
    a("'==== LAYER 7 ====")
    a('package "Layer 7 — Observability & Feedback" as L7 #607D8B {')
    a("  together {")
    a(f'    component "Audit Logger" as AL {al}')
    a(f'    component "Cost Tracker" as CT {ACTIVE}')
    a(f'    component "Evaluation (RAGAS)" as EV {DEFAULT}')
    a(f'    component "A/B Testing" as AB {DEFAULT}')
    a(f'    component "Feedback Loop" as FL {DEFAULT}')
    a("  }")
    a("}")

    # Flows
    a("")
    a("'==== FLOWS ====")
    a("USER --> L0 : Query")
    a("L0 --> L1 : Classification Object")
    a("L1 --> RT")
    a("RT --> RAG : Knowledge")
    a("RT --> DL  : Simple")
    a("RT --> SUP : Complex")
    a("RT --> FB  : Out-of-Scope")
    a("RAG --> EM")
    a("EM --> CS")
    a("CS --> CR")
    a("CR --> RR")
    a("RR --> CW")
    a("CH ..> DL : Cache Hit")
    a("SUP --> MCP")
    a("MCP --> TR")
    a("SUP --> MM")
    a("SUP --> A1")
    a("SUP --> A2")
    a("SUP --> A3")
    a("SUP --> A4")
    a("A1 --> DL")
    a("A2 --> DL")
    a("A3 --> DL")
    a("A4 --> DL")
    a("FB --> FST")
    a("DL --> TMP")
    a("TMP --> TK")
    a("TK --> HAL")
    a("HAL --> CITE")
    a("CITE --> CONF")
    a("CONF --> RF")
    a("RF --> OG")
    a("OG --> RLC")
    a("RLC --> ESC")
    a("ESC --> USER : Response")
    a("RF ..> AL")
    a("RF ..> CT")
    a("RF ..> EV")
    a("EV --> AB")
    a("FL --> PTM : Human Feedback")
    a("AB --> PTM : Template Optimization")

    # Legend
    a("")
    a("legend right")
    a("  |= Colour       |= Meaning                    |")
    a("  | <#00BCD4> | Active / on the hot path    |")
    a("  | <#FFFFFF> | Present (default)           |")
    a("  | <#ECEFF1> | Not triggered for this query|")
    a("endlegend")
    a("")
    a("@enduml")

    return "\n".join(lines)
