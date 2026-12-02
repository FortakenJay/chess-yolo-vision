---
name: swap-ai-provider
description: Changes or adds the AI that words the coach's comments (Gemini, Groq, OpenRouter, OpenAI, Anthropic, Nebius, Ollama, any OpenAI-compatible server), or debugs a failing AI key or model. Use when the user wants another model or provider, when `python run.py ai check` fails, or when the coach page says "no AI key".
---

# Swap the AI

One client (`ai/client.py`) talks to every provider through the OpenAI chat-completions shape. A
provider is one row in `ai/providers.py`. The key lives in `.env`, never in `config.yaml` or code.

## Change provider or model (no code)

1. `.env`: paste the provider's key (`GEMINI_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY`,
   `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `NEBIUS_API_KEY`, or `AI_API_KEY` for `custom`).
2. `config.yaml` → `ai.provider` (`auto` follows whichever key is present) and, if the provider has
   no default model, `ai.model`.
3. `python run.py ai models` lists what the key can use. `python run.py ai check` sends one request.

Never read, print or commit `.env`. To see why the AI is off, run `python run.py doctor`.

## Add a provider (one row)

```python
Provider(
    key="name",
    label="Name",
    base_url="https://.../v1",
    key_env=("NAME_API_KEY",),
    model="fast-model",
    review_model="",
    key_url="https://.../keys",
    note="...",
    extra={},
)
```

- `base_url` must serve `POST /chat/completions` and ideally `GET /models`.
- `extra` holds provider-only request fields (e.g. a reasoning switch). The client drops them if the
  API answers 400/422 and remembers, so a wrong `extra` degrades instead of failing.
- Model ids go stale. Look the current id up in the provider's docs before writing a default; leave
  `model=""` if unsure, so the user is told to set `ai.model`.
- Add the key name to `.env.example` and the table in `docs/humans/Pick-your-AI.md`, and add it to
  `AUTO_ORDER` only if `auto` should pick it up.

## Invariants (do not break)

- **The AI words, the engine judges.** `coach/coach.py` decides whether to speak from engine numbers
  alone. Never send the model a position and ask if a move was good.
- **Facts in, one sentence out.** The prompt is `LIVE_SYSTEM` plus the facts from `mistake_facts` /
  `threat_facts`. The page shows those facts next to each comment; keep that true.
- **Never stall the game.** Every AI call has a template fallback (`Coach._say`). No key, a timeout,
  a 429 or an empty answer must end in a template sentence, not an exception.
- Live comments want a fast, small model. Do not default to a slow reasoning model.

## Test

`python -m pytest tests/test_ai.py -q` runs with canned responses, no network. Add a case there for
any new adaptation in `ChatClient._adapt`.

Manual for people: `docs/humans/Pick-your-AI.md`.
