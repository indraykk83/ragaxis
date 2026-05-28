"""
chatbot.py

Enterprise AI Architecture Advisor Chatbot.

Flow for every user message:
  1. Check for slash commands (/help, /exit, /debug, etc.)
  2. Classify query across 8 axes
  3. Try Rule Engine  → instant answer if matched
  4. Fallback to Llama 3.1 8B via Ollama (OpenAI-compatible API)
  5. If Ollama not running → show helpful error with setup instructions

Run:
  python chatbot.py
  python chatbot.py --debug      # show 8-axis classification for every query
"""

import argparse
import os
import sys
from datetime import datetime

from pathlib import Path
from classifier import classify
from diagram_builder import build_puml
from rule_engine import match as rule_match
from tech_stack_advisor import run_advisor
from blueprint_builder import run_blueprint_wizard
from llm_config import create_openai_client, resolve_llm_config

# ─────────────────────────────────────────────────────────────────────────────
# ANSI colour helpers (no external dependencies)
# ─────────────────────────────────────────────────────────────────────────────
def _c(text: str, code: str) -> str:
    """Wrap text in ANSI colour code."""
    return f"\033[{code}m{text}\033[0m"

def cyan(t):    return _c(t, "96")
def green(t):   return _c(t, "92")
def yellow(t):  return _c(t, "93")
def red(t):     return _c(t, "91")
def grey(t):    return _c(t, "90")
def bold(t):    return _c(t, "1")


# ─────────────────────────────────────────────────────────────────────────────
# System prompt for LLM — gives the model architectural context
# ─────────────────────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are an Enterprise AI Architecture Advisor specialising in multi-agent RAG systems.

You are deeply familiar with:
- The 8-axis query classification framework (Intent, Complexity, Domain, Interaction Type,
  Sentiment, Urgency, Input Format, Data Sensitivity)
- A 7-layer architecture: L0 Classifier → L1 Input Processing → L2 Routing →
  L3 Retrieval Quality → L4 Generation Quality → L5 Orchestration → L6 Response Control →
  L7 Observability & Feedback
- Technology options: Ollama, LangGraph, CrewAI, Chroma, Qdrant, FAISS, Presidio,
  NeMo Guardrails, LangSmith, RAGAS, MCP, vLLM, sentence-transformers, etc.

Guidelines:
- Be concise and precise. Prefer bullet points and short paragraphs.
- When recommending tools, always mention free/open-source options first.
- If a question is outside enterprise AI architecture, gently redirect.
- Do not fabricate features or version numbers.
"""

# ─────────────────────────────────────────────────────────────────────────────
# LLM client
# ─────────────────────────────────────────────────────────────────────────────
def _call_llm(client, history: list[dict], model: str, uses_ollama_fallback: bool) -> str:
    """Call an OpenAI-compatible LLM with conversation history."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history

    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.3,
            max_tokens=1024,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        err = str(e)
        if uses_ollama_fallback and ("connection" in err.lower() or "refused" in err.lower()):
            return (
                red("Ollama is not running.") + "\n\n"
                "To start it:\n"
                "  1. Install Ollama:  https://ollama.com\n"
                "  2. Pull the model:  ollama pull llama3.1\n"
                "  3. Start server:    ollama serve\n"
                "  4. Retry your question.\n\n"
                "Or set a different model:  set OLLAMA_MODEL=mistral"
            )
        if "401" in err or "unauthorized" in err.lower() or "authentication" in err.lower():
            return red("LLM authentication failed. Check LLM_API_KEY (or OPENAI_API_KEY).")
        return red(f"LLM error: {err}")


# ─────────────────────────────────────────────────────────────────────────────
# Display helpers
# ─────────────────────────────────────────────────────────────────────────────
def _print_classification(c: dict):
    route_map = {
        "rag":        cyan("RAG Pipeline"),
        "supervisor": yellow("Supervisor LLM"),
        "direct":     green("Direct LLM"),
        "fallback":   red("Fallback"),
    }
    from diagram_builder import _route
    route = route_map.get(_route(c), _route(c))

    print(grey("  ┌─ 8-Axis Classification ────────────────────────────────────"))
    print(grey(f"  │ Intent: {c['intent']:<18} Complexity: {c['complexity']:<12} Domain: {c['domain']}"))
    print(grey(f"  │ Type:   {c['interaction_type']:<18} Sentiment: {c['sentiment']:<12} Urgency: {c['urgency']}"))
    print(grey(f"  │ Format: {c['input_format']:<18} Sensitivity: {c['data_sensitivity']}"))
    print(grey(f"  │ Route → ") + route)
    print(grey("  └────────────────────────────────────────────────────────────"))


def _print_history(history: list[dict]):
    if not history:
        print(grey("  No conversation history yet."))
        return
    print()
    for i, msg in enumerate(history):
        role = bold("You") if msg["role"] == "user" else cyan("Bot")
        print(f"  [{i+1}] {role}: {msg['content'][:120]}{'...' if len(msg['content']) > 120 else ''}")
    print()


def _print_full_help():
    print()
    print(bold("  Commands:"))
    rows = [
        ("/help",      "Show this help"),
        ("/axes",      "Show the 8-axis classification framework"),
        ("/layers",    "Show all 7 architecture layers"),
        ("/llms",      "Show free / open-source LLM options"),
        ("/stack",     "Launch interactive technology stack advisor"),
        ("/classify",  "Classify queries and generate PlantUML diagrams"),
        ("/blueprint", "Generate a Markdown development blueprint file"),
        ("/provider",  "Show active LLM provider/model configuration"),
        ("/debug",     "Toggle 8-axis classification display on/off"),
        ("/history",   "Show conversation history"),
        ("/clear",     "Clear conversation history"),
        ("/exit",      "Quit the chatbot"),
    ]
    for cmd, desc in rows:
        print(f"  {cyan(cmd):<25} {desc}")
    print()
    print(bold("  Or just type any question — answered by rule engine or configurable LLM fallback."))
    print()


def _run_classify_mode():
    """Prompt for queries, classify them, generate PUML diagrams."""
    OUTPUT_DIR = Path(__file__).parent / "output"
    print()
    print(bold(cyan("  ── Query Classifier Mode ──")))
    print(grey("  Enter queries one by one, or comma-separated. Empty line to finish."))
    print()

    queries = []
    while True:
        try:
            raw = input(grey(f"  Query {len(queries)+1}: ")).strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not raw:
            break
        for part in raw.split(","):
            q = part.strip()
            if q:
                queries.append(q)

    if not queries:
        print(grey("  No queries entered."))
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print()
    for i, query in enumerate(queries, start=1):
        c = classify(query)
        from diagram_builder import _route
        route = _route(c)
        puml = build_puml(query, c, i)
        path = OUTPUT_DIR / f"query_{i:02d}.puml"
        path.write_text(puml, encoding="utf-8")
        short = (query[:50] + "...") if len(query) > 50 else query
        print(f"  {green('✓')} [{cyan(route.upper())}] {short}")
        print(grey(f"      Saved → {path}"))
    print()
    print(grey("  Render: open .puml in VS Code (Alt+D) or paste into plantuml.com"))
    print()


def _print_banner():
    print()
    print(bold(cyan("╔══════════════════════════════════════════════════════════╗")))
    print(bold(cyan("║   Enterprise AI Architecture Advisor                     ║")))
    print(bold(cyan("║   Rule Engine → OpenAI-compatible LLM Fallback           ║")))
    print(bold(cyan("╚══════════════════════════════════════════════════════════╝")))
    print()
    print(grey("  Type your question. Commands: /help /axes /layers /llms /stack /classify /blueprint"))
    print(grey("  /provider  /debug  /history  /clear  /exit"))
    print()


def _print_source(source: str, provider_label: str, model: str):
    if source == "rule":
        label = green("● Rule Engine")
    else:
        label = yellow(f"● {model} via {provider_label}")
    print(grey(f"  [{label}{grey(']')}"))


# ─────────────────────────────────────────────────────────────────────────────
# Main chatbot loop
# ─────────────────────────────────────────────────────────────────────────────
def run_chatbot(debug: bool = False):
    _print_banner()

    llm_config = resolve_llm_config(default_model="llama3.1")
    client = create_openai_client(llm_config)
    history: list[dict] = []
    debug_mode = debug

    if client is None:
        print(yellow("  openai package not installed. LLM fallback disabled."))
        print(grey("  Run: pip install openai    to enable configurable LLM fallback.\n"))
    else:
        print(grey(f"  LLM: {llm_config.model} via {llm_config.provider_label}"))
        if llm_config.base_url:
            print(grey(f"  Endpoint: {llm_config.base_url}"))
        print()

    while True:
        try:
            user_input = input(bold(cyan("  You: "))).strip()
        except (EOFError, KeyboardInterrupt):
            print("\n" + grey("  Goodbye!"))
            break

        if not user_input:
            continue

        q = user_input.lower()

        # ── Slash commands ───────────────────────────────────────────────────
        if q in ("/exit", "/quit", "exit", "quit", "bye"):
            print(grey("  Goodbye! Architecture diagrams are in output/"))
            break

        if q == "/clear":
            history.clear()
            print(green("  ✓ Conversation history cleared."))
            continue

        if q == "/history":
            _print_history(history)
            continue

        if q == "/debug":
            debug_mode = not debug_mode
            state = green("ON") if debug_mode else red("OFF")
            print(f"  Debug mode: {state}")
            continue

        if q == "/help":
            _print_full_help()
            continue

        if q == "/stack":
            run_advisor()
            continue

        if q == "/classify":
            _run_classify_mode()
            continue

        if q == "/blueprint":
            run_blueprint_wizard()
            continue

        if q == "/provider":
            print()
            print(bold("  Active LLM Configuration"))
            print(grey(f"  Provider: {llm_config.provider_label}"))
            print(grey(f"  Model:    {llm_config.model}"))
            print(grey(f"  Base URL: {llm_config.base_url or '(default OpenAI endpoint)'}"))
            print(grey("  API Key:  configured" if llm_config.api_key else "  API Key:  missing"))
            print()
            continue

        # ── Classify ─────────────────────────────────────────────────────────
        classification = classify(user_input)

        if debug_mode:
            _print_classification(classification)

        # ── Rule engine ──────────────────────────────────────────────────────
        rule_response = rule_match(user_input)

        if rule_response:
            print()
            print(f"  {cyan('Bot:')} {rule_response}")
            print()
            _print_source("rule", llm_config.provider_label, llm_config.model)
            print()
            # Add to history for multi-turn context (without rule tag)
            history.append({"role": "user",      "content": user_input})
            history.append({"role": "assistant",  "content": rule_response})
            continue

        # ── LLM fallback ─────────────────────────────────────────────────────
        if client is None:
            print()
            print(f"  {cyan('Bot:')} " + red("LLM unavailable. Install openai: pip install openai"))
            print(grey("  I can still answer rule-based questions. Try: /help"))
            print()
            continue

        # Add axis context to LLM message for better grounding
        enriched = (
            f"{user_input}\n\n"
            f"[Classification — Intent: {classification['intent']}, "
            f"Domain: {classification['domain']}, "
            f"Interaction: {classification['interaction_type']}]"
        )
        history.append({"role": "user", "content": enriched})

        print()
        print(grey("  Thinking..."), end="\r")
        llm_response = _call_llm(client, history, llm_config.model, llm_config.uses_ollama_fallback)
        print(f"  {cyan('Bot:')} {llm_response}")
        print()
        _print_source("llm", llm_config.provider_label, llm_config.model)
        print()

        # Store clean version in history
        history[-1] = {"role": "user",      "content": user_input}
        history.append({"role": "assistant", "content": llm_response})

        # Keep history bounded to last 20 turns to avoid token overflow
        if len(history) > 20:
            history = history[-20:]


# ─────────────────────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="Enterprise AI Architecture Advisor Chatbot"
    )
    parser.add_argument(
        "--debug", action="store_true",
        help="Show 8-axis classification for every query."
    )
    args = parser.parse_args()
    run_chatbot(debug=args.debug)


if __name__ == "__main__":
    main()
