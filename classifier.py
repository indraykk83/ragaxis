"""
classifier.py
8-Axis Query Classifier — LLM-based with rule-based fallback.
"""

import json
import re

# ─────────────────────────────────────────────────────────────────────────────
# Axis definitions
# ─────────────────────────────────────────────────────────────────────────────
AXES = {
    "intent":           ["Informational", "Transactional", "Analytical", "Conversational", "Clarification"],
    "complexity":       ["Simple", "Compound", "Multi-turn"],
    "domain":           ["Business/Pricing/Sales", "Technical/IT", "Operations/Support",
                         "Finance", "HR", "General Knowledge", "Out-of-scope"],
    "interaction_type": ["Knowledge Retrieval", "Transformation", "Analysis", "Task Execution"],
    "sentiment":        ["Neutral", "Positive", "Negative"],
    "urgency":          ["Urgent", "Routine"],
    "input_format":     ["Text", "Document", "Multimodal"],
    "data_sensitivity": ["Public", "Internal", "Confidential"],
}

SYSTEM_PROMPT = """You are an expert query classifier for an enterprise AI system.
Classify the given user query across exactly 8 axes.
Return ONLY a valid JSON object with these exact keys and exactly one value from the allowed options per key:

{axes_json}

Rules:
- Return ONLY the JSON object, no explanation, no markdown fences.
- Every key must be present.
- Values must exactly match one of the allowed options (case-sensitive).
"""


def classify(query: str, client=None, model: str = "gpt-4o-mini") -> dict:
    """
    Classify a query across 8 axes.
    Uses OpenAI LLM if `client` is provided, otherwise falls back to rule-based.
    """
    if client:
        try:
            return _llm_classify(query, client, model=model)
        except Exception as e:
            print(f"  [LLM fallback] {e} — using rule-based classifier.")
    return _rule_based_classify(query)


# ─────────────────────────────────────────────────────────────────────────────
# LLM classifier
# ─────────────────────────────────────────────────────────────────────────────
def _llm_classify(query: str, client, model: str) -> dict:
    axes_json = json.dumps(AXES, indent=2)
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT.format(axes_json=axes_json)},
            {"role": "user",   "content": f"Classify this query: {query}"},
        ],
        response_format={"type": "json_object"},
        temperature=0.0,
    )
    result = json.loads(response.choices[0].message.content)
    return _validate(result)


# ─────────────────────────────────────────────────────────────────────────────
# Rule-based fallback classifier
# ─────────────────────────────────────────────────────────────────────────────
def _rule_based_classify(query: str) -> dict:
    q = query.lower()

    # ── Intent ─────────────────────────────────────────────────────────────
    if any(w in q for w in ["schedule", "apply", "create", "update", "delete", "run", "send", "execute", "book", "fix", "resolve", "deploy", "restart", "rollback"]):
        intent = "Transactional"
    elif any(w in q for w in ["analyze", "analyse", "compare", "why", "impact", "trend", "what if", "forecast", "predict"]):
        intent = "Analytical"
    elif any(w in q for w in ["hi", "hello", "thanks", "how are you", "good morning", "hey"]):
        intent = "Conversational"
    elif any(w in q for w in ["mean", "clarify", "which one", "do you mean", "what do you"]):
        intent = "Clarification"
    else:
        intent = "Informational"

    # ── Complexity ─────────────────────────────────────────────────────────
    if any(w in q for w in ["and then", "also", "compare", "versus", " vs ", "multiple", "both"]):
        complexity = "Compound"
    elif any(w in q for w in ["now filter", "now show", "based on that", "follow up", "from earlier", "as i said"]):
        complexity = "Multi-turn"
    else:
        complexity = "Simple"

    # ── Domain ─────────────────────────────────────────────────────────────
    if any(w in q for w in ["code", "python", "java", "error", "bug", "api", "database", "sql", "script", "function", "debug"]):
        domain = "Technical/IT"
    elif any(w in q for w in ["salary", "leave", "hr", "employee", "policy", "payroll", "appraisal", "onboard"]):
        domain = "HR"
    elif any(w in q for w in ["revenue", "npv", "irr", "finance", "budget", "cost", "profit", "loss", "p&l", "balance sheet"]):
        domain = "Finance"
    if any(w in q for w in ["order", "shipment", "delivery", "support", "ticket", "incident", "outage", "sla", "system is down", "system down", "service down", "not working", "pipeline fail", "pipeline is", "blocking"]):
        domain = "Operations/Support"
    elif any(w in q for w in ["price", "discount", "sales", "sku", "margin", "promo", "elasticity", "demand"]):
        domain = "Business/Pricing/Sales"
    elif any(w in q for w in ["lottery", "lucky number", "future stock price", "predict the market"]):
        domain = "Out-of-scope"
    else:
        domain = "General Knowledge"

    # ── Interaction Type ────────────────────────────────────────────────────
    if any(w in q for w in ["summarize", "summarise", "translate", "rewrite", "format", "convert", "paraphrase", "shorten"]):
        interaction_type = "Transformation"
    elif any(w in q for w in ["schedule", "run", "execute", "create", "send", "apply", "book", "set up", "deploy"]):
        interaction_type = "Task Execution"
    elif any(w in q for w in ["analyze", "analyse", "compare", "trend", "why", "insight", "what if", "impact", "forecast"]):
        interaction_type = "Analysis"
    else:
        interaction_type = "Knowledge Retrieval"

    # ── Sentiment ──────────────────────────────────────────────────────────
    if any(w in q for w in ["frustrat", "angry", "broken", "terrible", "useless", "slow", "wrong", "disappoint", "awful", "hate", "down", "fail", "error", "not working", "blocking", "issue", "problem", "crash", "bug"]):
        sentiment = "Negative"
    elif any(w in q for w in ["great", "awesome", "love", "excellent", "thank", "perfect", "brilliant", "well done"]):
        sentiment = "Positive"
    else:
        sentiment = "Neutral"

    # ── Urgency ────────────────────────────────────────────────────────────
    if any(w in q for w in ["urgent", "immediately", "asap", "critical", "down", "right now", "emergency", "blocking", "p0", "p1"]):
        urgency = "Urgent"
    else:
        urgency = "Routine"

    # ── Input Format ───────────────────────────────────────────────────────
    if any(w in q for w in ["pdf", "document", "file", "attachment", "spreadsheet", "excel", "csv", "word doc"]):
        input_format = "Document"
    elif any(w in q for w in ["image", "picture", "photo", "screenshot", "video", "chart image"]):
        input_format = "Multimodal"
    else:
        input_format = "Text"

    # ── Data Sensitivity ───────────────────────────────────────────────────
    if any(w in q for w in ["salary", "confidential", "private", "personal", "pii", "secret", "password", "ssn", "medical"]):
        data_sensitivity = "Confidential"
    elif any(w in q for w in ["internal", "company data", "employee", "sales performance", "quarterly", "our team", "our system"]):
        data_sensitivity = "Internal"
    else:
        data_sensitivity = "Public"

    return {
        "intent":           intent,
        "complexity":       complexity,
        "domain":           domain,
        "interaction_type": interaction_type,
        "sentiment":        sentiment,
        "urgency":          urgency,
        "input_format":     input_format,
        "data_sensitivity": data_sensitivity,
    }


# ─────────────────────────────────────────────────────────────────────────────
# Validation
# ─────────────────────────────────────────────────────────────────────────────
def _validate(result: dict) -> dict:
    for key, options in AXES.items():
        if key not in result or result[key] not in options:
            result[key] = options[0]
    return result
