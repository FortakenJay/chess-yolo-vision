# Pick your AI

The coach speaks in one of two voices. Without a key it uses a template: correct, a bit stiff.
With a key, an AI turns the same facts into a sentence a person would say. One free key is all the
setup.

## The free way: Gemini, two minutes

1. Open [aistudio.google.com/apikey](https://aistudio.google.com/apikey) and sign in with a Google account.
2. Press **Create API key** and copy it.
3. In the project folder, copy the example file:

```bash
cp .env.example .env
```

4. Open `.env` and paste the key after `GEMINI_API_KEY=`.
5. Check it:

```bash
python run.py ai check
```

It sends one sample verdict (a knight fork) and prints the AI's sentence, then `PASS` and how long
it took. Or it prints the reason it failed: a rejected key, an unknown model, a rate limit.

That is it. `config.yaml` says `ai.provider: auto`, which means "use whichever key is in `.env`".
Start the coach and the header of the web page names the AI.

`.env` is git-ignored. Your key never goes into `config.yaml`, a commit or a screenshot.

## Any other AI

Paste a different key instead and the coach follows it. All of these speak the same chat API, so
one client serves them all.

| `ai.provider` | Key in `.env` | Default model | Notes |
|---|---|---|---|
| `gemini` | `GEMINI_API_KEY` | `gemini-3.5-flash-lite` | Free tier. The default |
| `groq` | `GROQ_API_KEY` | set `ai.model` | Free tier, very fast |
| `openrouter` | `OPENROUTER_API_KEY` | set `ai.model` | One key, hundreds of models, some free |
| `openai` | `OPENAI_API_KEY` | set `ai.model` | |
| `anthropic` | `ANTHROPIC_API_KEY` | `claude-haiku-5-5` | Through Anthropic's OpenAI-compatible endpoint |
| `nebius` | `NEBIUS_API_KEY` | `nvidia/nemotron-3-super-120b-a12b` | NVIDIA Nemotron, what the hackathon build used |
| `ollama` | none | set `ai.model` | A model on your own computer. No key, no internet |
| `custom` | `AI_API_KEY` | set `ai.model` and `ai.base_url` | Any server that speaks the OpenAI chat API |
| `off` | | | Template sentences only |

Model names go stale within months. Where the table says "set `ai.model`", ask the provider what
your key can use:

```bash
python run.py ai models
```

Then put one in `config.yaml`:

```yaml
ai:
  provider: groq
  model: the-name-you-picked
```

With `provider: auto` and several keys in `.env`, the first one in the table's order wins. Name the
provider to be sure.

### A model on your own laptop

Good for a club night with bad Wi-Fi. Install [Ollama](https://ollama.com), pull a small model, then:

```yaml
ai:
  provider: ollama
  model: the-model-you-pulled
```

### Your own server

```yaml
ai:
  provider: custom
  base_url: http://my-server:8080/v1
  model: my-model
```

The key, if the server wants one, goes in `.env` as `AI_API_KEY`.

## What the AI is allowed to do

It words. It does not judge.

The engine decides whether a move was a mistake, what punishes it and what the tactic is. The AI
receives those facts and one instruction: say it in one sentence, at most 25 words, using only the
moves and squares it was given. This is what it gets for a blunder:

```text
Situation: the player (Black) just made a blunder.
Move played: 14... Qc7
Engine evaluation: before the move -0.1 pawns for you; after it -4.7 pawns for you.
Engine's best move instead: Nf6
Opponent's strongest reply now: Nxd5 Qd8 Nxe7+ Qxe7
Tactic on the board: Nxd5: the knight attacks the queen on c7 and the bishop on e7 at once
Recurring pattern from the player's past games: 3rd game in a row with knight forks
```

Language models invent chess moves when asked to analyse. Asked only to rephrase, they have
nothing to invent. On the web page, every comment has an **Engine facts sent to the AI** fold: open
it and compare.

Because the job is small, a small model is the right one. A fast, cheap model answers in about a
second, which matters while your opponent is thinking. Big reasoning models are slower and gain
nothing here.

## When the AI is not there

The coach never waits on it and never goes quiet because of it.

| What happens | What the coach does |
|---|---|
| No key | Template sentence. The page header says `no AI key: template comments` |
| No internet, timeout, rate limit | Template for that comment; the AI is tried again on the next one |
| The model answers with nothing | Template |

A template comment reads like this: *Blunder: Qc7 allows Nxd5: the knight attacks the queen on c7
and the bishop on e7 at once. Nf6 was the move.*

## The optional second job: unsure moves

`ai.check_unsure_moves: true` gives the AI one more task. When the camera can't decide between two
or three moves, it sends the before and after photos and the candidates, and the AI picks. It may
only answer with a move from the list; anything else is ignored and you are asked as usual. It
needs a model that reads images and costs one request per unsure move. It is off by default,
because the camera's own re-read settles most cases for free.

## Add a provider

One row in [`ai/providers.py`](../../ai/providers.py):

```python
Provider(
    key="myprovider",  # the name for config.yaml
    label="My Provider",
    base_url="https://api.example.com/v1",  # must serve POST /chat/completions
    key_env=("MYPROVIDER_API_KEY",),
    model="their-fast-model",
    key_url="https://example.com/keys",
)
```

Providers differ in small ways (one renames `max_tokens`, another rejects `temperature`). The
client in [`ai/client.py`](../../ai/client.py) adapts on the first rejected request and remembers.

Stuck? [Troubleshooting](Troubleshooting.md#ai-and-coach) lists the messages and their fixes.

*Jih et al., 2026*
