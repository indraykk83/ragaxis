"""
main.py
Query Classifier — entry point.

Usage examples
──────────────
# Single query
python main.py "Why did the sales pipeline fail this morning?"

# Multiple queries as separate args
python main.py "What is price elasticity?" "Fix this Python error" "Schedule a meeting"

# Multiple queries comma-separated in one string
python main.py "What is price elasticity?, Fix this Python error, Schedule a meeting"

# Interactive mode (no args)
python main.py

# With OpenAI LLM classifier (set OPENAI_API_KEY env var)
python main.py --llm "Analyze quarterly revenue trends"

# Technology stack advisor (interactive questionnaire)
python main.py --stack
"""

import argparse
import os
import sys
from pathlib import Path

from classifier import classify
from diagram_builder import build_puml
from tech_stack_advisor import run_advisor
from llm_config import create_openai_client, resolve_llm_config

OUTPUT_DIR = Path(__file__).parent / "output"

# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────
def _parse_queries(raw: list[str]) -> list[str]:
    """
    Accept queries as:
      - multiple positional args: ["q1", "q2", "q3"]
      - single comma-separated string: ["q1, q2, q3"]
      - mix: ["q1, q2", "q3"]
    Returns a flat deduplicated list of stripped non-empty strings.
    """
    queries = []
    for item in raw:
        for part in item.split(","):
            q = part.strip()
            if q:
                queries.append(q)
    return queries


def _get_llm_client_and_model():
    """Return (client, model, config) for OpenAI-compatible LLM classification."""
    config = resolve_llm_config(default_model="gpt-4o-mini")
    client = create_openai_client(config)
    if client is None:
        print("  [info] openai package not installed — using rule-based classifier.")
    return client, config.model, config


def _print_classification(query: str, c: dict, index: int):
    """Pretty-print classification results to the terminal."""
    width = 60
    print()
    print("─" * width)
    print(f"  Query #{index}: {query}")
    print("─" * width)
    rows = [
        ("1. Intent",           c["intent"]),
        ("2. Complexity",       c["complexity"]),
        ("3. Domain",           c["domain"]),
        ("4. Interaction Type", c["interaction_type"]),
        ("5. Sentiment",        c["sentiment"]),
        ("6. Urgency",          c["urgency"]),
        ("7. Input Format",     c["input_format"]),
        ("8. Data Sensitivity", c["data_sensitivity"]),
    ]
    for label, value in rows:
        print(f"  {label:<22} {value}")
    print("─" * width)


def _save_puml(puml: str, index: int) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / f"query_{index:02d}.puml"
    path.write_text(puml, encoding="utf-8")
    return path


def _print_route_summary(query: str, c: dict):
    """Print a one-line routing decision."""
    from diagram_builder import _route, _primary_agent
    route = _route(c)
    agent = _primary_agent(c["domain"]) if route == "supervisor" else "—"
    agent_names = {"A1": "Analysis Agent", "A2": "Task Agent", "A3": "Code Agent", "A4": "Domain Agent", "—": "—"}
    print(f"  → Route: {route.upper():12}  Agent: {agent_names[agent]}")


def _interactive_mode(client) -> list[str]:
    """Prompt user to enter queries one by one."""
    print()
    print("  Interactive mode — enter queries one by one.")
    print("  Press Enter on an empty line when done.")
    print()
    queries = []
    while True:
        try:
            q = input(f"  Query {len(queries)+1}: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not q:
            break
        queries.append(q)
    return queries


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="8-Axis Query Classifier — generates tailored PlantUML architecture diagrams.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "queries",
        nargs="*",
        help="One or more queries. Comma-separate multiple queries in a single string.",
    )
    parser.add_argument(
        "--llm",
        action="store_true",
        default=False,
        help="Use OpenAI LLM classifier (requires OPENAI_API_KEY env var).",
    )
    parser.add_argument(
        "--stack",
        action="store_true",
        default=False,
        help="Launch interactive technology stack advisor.",
    )
    args = parser.parse_args()

    # Technology stack advisor — standalone mode
    if args.stack:
        run_advisor()
        sys.exit(0)

    # OpenAI-compatible client (optional)
    client = None
    llm_model = "gpt-4o-mini"
    llm_config = None
    if args.llm:
        client, llm_model, llm_config = _get_llm_client_and_model()

    if args.llm and client is None:
        print("  [warn] --llm flag set but openai package is missing.")
        print("         Falling back to rule-based classifier.\n")
    elif args.llm and client is not None:
        print(f"  [info] LLM classification enabled: {llm_model} via {llm_config.provider_label}")
        if llm_config.base_url:
            print(f"  [info] Endpoint: {llm_config.base_url}")
        print()

    # Collect queries
    if args.queries:
        queries = _parse_queries(args.queries)
    else:
        queries = _interactive_mode(client)

    if not queries:
        print("\n  No queries provided. Exiting.")
        sys.exit(0)

    # ── Process each query ──────────────────────────────────────────────────
    print()
    print("=" * 60)
    print("  8-AXIS QUERY CLASSIFIER")
    print("=" * 60)

    saved_files = []
    for i, query in enumerate(queries, start=1):
        c = classify(query, client, model=llm_model)
        _print_classification(query, c, i)
        _print_route_summary(query, c)

        puml = build_puml(query, c, i)
        path = _save_puml(puml, i)
        saved_files.append(path)
        print(f"  ✓ Diagram saved → {path}")

    # ── Summary ─────────────────────────────────────────────────────────────
    print()
    print("=" * 60)
    print(f"  {len(queries)} query/queries processed.")
    print(f"  Output folder: {OUTPUT_DIR}")
    print()
    print("  To render diagrams:")
    print("    Option A — VS Code: install 'PlantUML' extension, open .puml, press Alt+D")
    print("    Option B — Online:  paste into https://www.plantuml.com/plantuml/uml")
    print("    Option C — CLI:     java -jar plantuml.jar output/*.puml -tpng")
    print("=" * 60)
    print()


if __name__ == "__main__":
    main()
