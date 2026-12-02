"""Who can write the coach's words. Add a row to add a provider.

Every provider here speaks the same OpenAI-style chat API, so one client (client.py) serves them
all. A row is: where to send the request, which .env variable holds the key, and a default model.
Model names go stale fast; `python run.py ai models` lists what your key can use today.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Provider:
    key: str  # the name used in config.yaml: ai.provider
    label: str
    base_url: str
    key_env: tuple[str, ...] = ()  # .env variables that may hold the key, first match wins
    model: str = ""  # live comments during the game: pick a fast one
    review_model: str = ""  # post-game review: may be slower and stronger
    key_url: str = ""  # where a person gets a key
    note: str = ""
    extra: dict = field(default_factory=dict)  # extra request fields; dropped if the API rejects them
    needs_key: bool = True


PROVIDERS: dict[str, Provider] = {
    p.key: p
    for p in (
        Provider(
            key="gemini",
            label="Google Gemini",
            base_url="https://generativelanguage.googleapis.com/v1beta/openai",
            key_env=("GEMINI_API_KEY", "GOOGLE_API_KEY"),
            model="gemini-3.5-flash-lite",
            review_model="gemini-3.8-flash",
            key_url="https://aistudio.google.com/apikey",
            note="Free tier through Google AI Studio. The default.",
            extra={"reasoning_effort": "low"},  # one sentence needs no long think
        ),
        Provider(
            key="groq",
            label="Groq",
            base_url="https://api.groq.com/openai/v1",
            key_env=("GROQ_API_KEY",),
            key_url="https://console.groq.com/keys",
            note="Free tier, very fast. Set ai.model (it hosts open models that change often).",
        ),
        Provider(
            key="openrouter",
            label="OpenRouter",
            base_url="https://openrouter.ai/api/v1",
            key_env=("OPENROUTER_API_KEY",),
            key_url="https://openrouter.ai/keys",
            note="One key for hundreds of models, some free. Set ai.model.",
        ),
        Provider(
            key="openai",
            label="OpenAI",
            base_url="https://api.openai.com/v1",
            key_env=("OPENAI_API_KEY",),
            key_url="https://platform.openai.com/api-keys",
            note="Set ai.model.",
        ),
        Provider(
            key="anthropic",
            label="Anthropic Claude",
            base_url="https://api.anthropic.com/v1",
            key_env=("ANTHROPIC_API_KEY",),
            model="claude-haiku-5-5",
            review_model="claude-sonnet-5-5",
            key_url="https://console.anthropic.com/settings/keys",
            note="Through Anthropic's OpenAI-compatible endpoint.",
        ),
        Provider(
            key="nebius",
            label="Nebius Token Factory (NVIDIA Nemotron)",
            base_url="https://api.tokenfactory.nebius.com/v1",
            key_env=("NEBIUS_API_KEY",),
            model="nvidia/nemotron-3-super-120b-a12b",
            review_model="nvidia/nemotron-3-ultra-550b-a55b",
            key_url="https://tokenfactory.nebius.com",
            note="What the hackathon build used.",
            extra={"chat_template_kwargs": {"enable_thinking": False}},
        ),
        Provider(
            key="ollama",
            label="Ollama (a model on this computer)",
            base_url="http://localhost:11434/v1",
            note="No key, no internet. Set ai.model to a model you pulled, e.g. `ollama pull <name>`.",
            needs_key=False,
        ),
        Provider(
            key="custom",
            label="Any OpenAI-compatible server",
            base_url="",
            note="Set ai.base_url and ai.model. The key goes in AI_API_KEY.",
        ),
    )
}

# `provider: auto` picks the first of these whose key is in .env
AUTO_ORDER = ("gemini", "groq", "openrouter", "openai", "anthropic", "nebius")
