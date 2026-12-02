"""One chat client for every provider in providers.py.

The coach never asks the AI to judge a move. The engine does that. The AI gets the engine's facts
and turns them into one sentence, so any model that can write English will do.
"""

from __future__ import annotations

import base64
import logging
import os
import re
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import requests

from .providers import AUTO_ORDER, PROVIDERS, Provider

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
GENERIC_KEY = "AI_API_KEY"  # works for whichever provider config.yaml names
_THINK = re.compile(r"<think>.*?(</think>|$)", re.DOTALL)


class AiError(RuntimeError):
    """The AI could not answer. The message says what to check."""


def clean(text: str) -> str:
    """Drop reasoning blocks and wrapping quotes that some models put around the answer."""
    text = _THINK.sub("", text or "").strip()
    if len(text) > 1 and text[0] == text[-1] and text[0] in "\"'":
        text = text[1:-1].strip()
    return text


@dataclass(frozen=True)
class AiConfig:
    provider: Provider
    api_key: str
    base_url: str
    model: str
    review_model: str


def resolve(
    provider: str = "auto",
    model: str = "",
    review_model: str = "",
    base_url: str = "",
    env: Mapping[str, str] | None = None,
) -> tuple[AiConfig | None, str]:
    """Settings + environment -> a config, or (None, why the AI is off)."""
    env = os.environ if env is None else env
    name = (provider or "auto").lower()
    if name in ("off", "none"):
        return None, "ai.provider is off"
    if name == "auto":
        name = next((p for p in AUTO_ORDER if any(env.get(k) for k in PROVIDERS[p].key_env)), "")
        if not name:
            if not env.get(GENERIC_KEY):
                return None, "no AI key in .env (copy .env.example to .env and paste a key: Gemini's is free)"
            name = "custom" if base_url else "gemini"
    if name not in PROVIDERS:
        return None, f"ai.provider is {name!r}; use one of: auto, off, {', '.join(PROVIDERS)}"
    p = PROVIDERS[name]
    key = env.get(GENERIC_KEY) or next((env[k] for k in p.key_env if env.get(k)), "")
    if p.needs_key and not key:
        where = f" ({p.key_url})" if p.key_url else ""
        return None, f"no key for {p.label}: set {' or '.join((*p.key_env, GENERIC_KEY))} in .env{where}"
    url = (base_url or p.base_url).rstrip("/")
    if not url:
        return None, "ai.provider is custom but ai.base_url is empty"
    chosen = model or p.model
    if not chosen:
        return None, f"{p.label} needs a model: set ai.model in config.yaml (`python run.py ai models` lists them)"
    return AiConfig(p, key, url, chosen, review_model or p.review_model or chosen), ""


class ChatClient:
    def __init__(self, config: AiConfig, timeout_s: float = 20.0) -> None:
        self.config = config
        self.timeout_s = timeout_s
        self.http = requests.Session()
        if config.api_key:
            self.http.headers["Authorization"] = f"Bearer {config.api_key}"
        self._extra = dict(config.provider.extra)
        self._tokens_field = "max_tokens"
        self._send_temperature = True
        self.last_latency_s: float | None = None

    @property
    def label(self) -> str:
        return f"{self.config.provider.label} · {self.config.model}"

    def chat(
        self,
        system: str,
        user: str,
        *,
        model: str = "",
        max_tokens: int = 400,
        temperature: float = 0.5,
        images: Sequence[bytes] = (),
        timeout_s: float | None = None,
    ) -> str:
        """One answer as plain text. `images` are JPEG bytes shown to the model before `user`."""
        content: str | list[dict] = user
        if images:
            content = [
                {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(i).decode()}}
                for i in images
            ]
            content.append({"type": "text", "text": user})
        body: dict = {
            "model": model or self.config.model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": content}],
            self._tokens_field: max_tokens,
            **self._extra,
        }
        if self._send_temperature:
            body["temperature"] = temperature
        start = time.monotonic()
        data = self._post(body, timeout_s or self.timeout_s)
        self.last_latency_s = time.monotonic() - start
        try:
            text = clean(data["choices"][0]["message"].get("content") or "")
        except (KeyError, IndexError, TypeError, AttributeError) as exc:
            raise AiError(f"unexpected answer shape from {self.config.provider.label}") from exc
        if not text:
            raise AiError("empty answer (the token budget may have gone to the model's reasoning)")
        logger.info("%s answered in %.1fs", body["model"], self.last_latency_s)
        return text

    def _post(self, body: dict, timeout_s: float) -> dict:
        url = f"{self.config.base_url}/chat/completions"
        for _ in range(4):  # each retry removes one thing this API didn't accept
            try:
                r = self.http.post(url, json=body, timeout=timeout_s)
            except requests.RequestException as exc:
                raise AiError(f"can't reach {self.config.provider.label} ({type(exc).__name__})") from exc
            if r.status_code not in (400, 422) or not self._adapt(body, r.text):
                break
        if r.ok:
            return r.json()
        raise AiError(self._explain(r))

    def _adapt(self, body: dict, error: str) -> bool:
        """Providers differ in small ways. Change the request to fit, and remember it."""
        if "max_completion_tokens" in error and "max_tokens" in body:
            body["max_completion_tokens"] = body.pop("max_tokens")
            self._tokens_field = "max_completion_tokens"
        elif "temperature" in error and "temperature" in body:
            del body["temperature"]
            self._send_temperature = False
        elif self._extra:
            for field in self._extra:
                body.pop(field, None)
            logger.info("%s rejected %s; sending without", self.config.provider.label, ", ".join(self._extra))
            self._extra = {}
        else:
            return False
        return True

    def _explain(self, r: requests.Response) -> str:
        p = self.config.provider
        hints = {
            401: f"the key was rejected. Check it in .env ({p.key_url})",
            403: f"the key isn't allowed to use this. Check it in .env ({p.key_url})",
            404: f"no model called {self.config.model!r} here. Run `python run.py ai models`",
            429: "rate limit reached. Free tiers allow a few requests a minute: wait, or pick a lighter model",
        }
        detail = hints.get(r.status_code) or " ".join(r.text.split())[:200]
        return f"{p.label} answered {r.status_code}: {detail}"

    def models(self) -> list[str]:
        try:
            r = self.http.get(f"{self.config.base_url}/models", timeout=15)
        except requests.RequestException as exc:
            raise AiError(f"can't reach {self.config.provider.label} ({type(exc).__name__})") from exc
        if not r.ok:
            raise AiError(self._explain(r))
        return sorted(m["id"].removeprefix("models/") for m in r.json().get("data", []))


def load_env() -> None:
    """Read the project's .env (keys already in the environment win)."""
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")


def connect(
    provider: str = "auto", model: str = "", review_model: str = "", base_url: str = "", timeout_s: float = 20.0
) -> tuple[ChatClient | None, str]:
    """The client for these settings and the key in .env, or (None, why it is off)."""
    load_env()
    config, why = resolve(provider, model, review_model, base_url)
    return (ChatClient(config, timeout_s), "") if config else (None, why)
