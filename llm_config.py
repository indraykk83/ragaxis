"""
llm_config.py

Shared LLM configuration helpers.

Supports any OpenAI-compatible endpoint via:
  - LLM_BASE_URL
  - LLM_API_KEY
  - LLM_MODEL

Backwards-compatible aliases still supported:
  - OPENAI_BASE_URL / OPENAI_API_KEY / OPENAI_MODEL
  - OLLAMA_BASE_URL / OLLAMA_MODEL
"""

import os
from dataclasses import dataclass


@dataclass
class LLMRuntimeConfig:
    model: str
    api_key: str
    base_url: str | None
    provider_label: str
    uses_ollama_fallback: bool


def _looks_like_ollama_url(url: str | None) -> bool:
    if not url:
        return False
    lowered = url.lower()
    return "11434" in lowered or "ollama" in lowered


def resolve_llm_config(default_model: str = "gpt-4o-mini") -> LLMRuntimeConfig:
    """
    Resolve runtime LLM config from env vars.

    Priority:
      1) LLM_* vars (generic for any OpenAI-compatible provider)
      2) OPENAI_* aliases
      3) Ollama fallback (no key required)
    """
    model = os.getenv("LLM_MODEL") or os.getenv("OPENAI_MODEL")
    base_url = os.getenv("LLM_BASE_URL") or os.getenv("OPENAI_BASE_URL")
    api_key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")

    if base_url and not api_key and _looks_like_ollama_url(base_url):
        api_key = "ollama"

    if api_key:
        resolved_model = model or default_model
        label = "OpenAI-compatible API" if base_url else "OpenAI API"
        return LLMRuntimeConfig(
            model=resolved_model,
            api_key=api_key,
            base_url=base_url,
            provider_label=label,
            uses_ollama_fallback=_looks_like_ollama_url(base_url),
        )

    # Backwards-compatible local fallback when no key is configured.
    ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
    ollama_model = os.getenv("OLLAMA_MODEL", "llama3.1")
    return LLMRuntimeConfig(
        model=model or ollama_model,
        api_key="ollama",
        base_url=base_url or ollama_base_url,
        provider_label="Ollama (local)",
        uses_ollama_fallback=True,
    )


def create_openai_client(config: LLMRuntimeConfig):
    """Create an OpenAI client from runtime config, or None if package missing."""
    try:
        from openai import OpenAI

        kwargs = {"api_key": config.api_key}
        if config.base_url:
            kwargs["base_url"] = config.base_url
        return OpenAI(**kwargs)
    except ImportError:
        return None
