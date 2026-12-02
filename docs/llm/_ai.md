# _ai

Globs: `ai/**` `chessreader/confirm.py` (class `LlmJudge`) `chessreader/doctor.py` (`cmd_ai`) `tests/test_ai.py` `.env.example`

## Shape

`ai.connect(provider, model, review_model, base_url, timeout_s) -> (ChatClient | None, why_off)`
loads `.env`, then `resolve()`. `ChatClient.chat(system, user, *, model="", max_tokens=400,
temperature=0.5, images=(), timeout_s=None) -> str`. `ChatClient.models() -> list[str]`.
Errors are `AiError` with a message that says what to check.

## Resolution order (`resolve`)

1. `provider` `off`/`none` → off.
2. `auto` → first of `AUTO_ORDER` whose key env var is set; else `AI_API_KEY` → `custom` if
   `base_url` else `gemini`; else off ("no AI key").
3. Key: `AI_API_KEY` wins, then the provider's `key_env`. `ollama` needs none.
4. Model: `ai.model` or the provider default; empty → off with "needs a model".

## Request adaptation (`ChatClient._adapt`, on HTTP 400/422)

`max_tokens` → `max_completion_tokens` when the error names it; drop `temperature` when the error
names it; else drop the provider's `extra` fields. Each change is remembered on the client.

## Callers

- `coach/coach.py` `Coach._say(facts, fallback)`: `chat(LIVE_SYSTEM, facts, max_tokens=600,
  temperature=0.6)`, truncated to 280 chars; any exception → template, source `"template"`.
- `chessreader/confirm.py` `LlmJudge.choose`: two JPEGs + candidates; accepts only a listed UCI move.
  On only when `ai.check_unsure_moves` (play) or `--ai` (replay).

## Rules

- No per-provider branches in callers. Differences go in `providers.py` (`extra`) or `_adapt`.
- Model ids go stale: verify against the provider's docs before changing a default. Leave `model=""`
  rather than guess.
- Gemini 3.x/4 cannot turn reasoning off; `reasoning_effort: "low"` is sent and the token budget
  (600) leaves room. An empty answer raises `AiError("empty answer ...")`.
- Tests use canned responses (`FakeHttp`); no network in CI. Live checks: `python run.py ai check`.
- Never read or echo `.env`.
