"""The AI client: one key in .env picks the provider, and small API differences are absorbed."""

import pytest

import ai
from ai.client import ChatClient, resolve
from ai.providers import PROVIDERS
from chessreader.confirm import LlmJudge


class FakeResponse:
    def __init__(self, status: int, payload=None, text: str = "") -> None:
        self.status_code, self._payload, self.text = status, payload, text
        self.ok = status < 400

    def json(self):
        return self._payload


def answer(text: str) -> FakeResponse:
    return FakeResponse(200, {"choices": [{"message": {"content": text}}]})


class FakeHttp:
    """Stands in for requests.Session: replays canned responses and records what was sent."""

    def __init__(self, *responses: FakeResponse) -> None:
        self.responses = list(responses)
        self.sent: list[dict] = []
        self.headers: dict = {}

    def post(self, url, json, timeout):
        self.sent.append({"url": url, **json})
        return self.responses.pop(0)


def client_for(provider: str, *responses: FakeResponse, model: str = "", **env) -> tuple[ChatClient, FakeHttp]:
    config, why = resolve(provider, model, env=env or {"AI_API_KEY": "k"})
    assert config is not None, why
    client = ChatClient(config)
    http = FakeHttp(*responses)
    client.http = http  # type: ignore[assignment]
    return client, http


def test_one_gemini_key_is_all_the_setup():
    config, _ = resolve("auto", env={"GEMINI_API_KEY": "abc"})
    assert config is not None
    assert config.provider.key == "gemini"
    assert config.base_url == "https://generativelanguage.googleapis.com/v1beta/openai"
    assert config.model == PROVIDERS["gemini"].model
    assert config.api_key == "abc"


def test_auto_follows_whichever_key_is_present():
    assert resolve("auto", env={"ANTHROPIC_API_KEY": "x"})[0].provider.key == "anthropic"
    assert resolve("auto", env={"AI_API_KEY": "x"})[0].provider.key == "gemini"  # the documented default
    custom = resolve("auto", base_url="http://box:8080/v1/", model="m", env={"AI_API_KEY": "x"})[0]
    assert (custom.provider.key, custom.base_url) == ("custom", "http://box:8080/v1")


@pytest.mark.parametrize(
    ("kwargs", "env", "why"),
    [
        ({"provider": "auto"}, {}, "no AI key"),
        ({"provider": "off"}, {"GEMINI_API_KEY": "x"}, "off"),
        ({"provider": "gemini"}, {}, "GEMINI_API_KEY"),
        ({"provider": "groq"}, {"GROQ_API_KEY": "x"}, "needs a model"),
        ({"provider": "custom", "model": "m"}, {"AI_API_KEY": "x"}, "base_url is empty"),
        ({"provider": "skynet"}, {}, "use one of"),
    ],
)
def test_when_the_ai_is_off_it_says_why(kwargs, env, why):
    config, reason = resolve(env=env, **kwargs)
    assert config is None
    assert why in reason


def test_a_local_model_needs_no_key():
    config, _ = resolve("ollama", model="some-model", env={})
    assert config is not None
    assert config.api_key == ""


def test_chat_sends_the_facts_and_cleans_the_answer():
    client, http = client_for("gemini", answer('<think>hmm</think>"That knight forks your king and rook."'))
    assert client.chat("be a coach", "facts") == "That knight forks your king and rook."
    sent = http.sent[0]
    assert sent["url"].endswith("/v1beta/openai/chat/completions")
    assert [m["role"] for m in sent["messages"]] == ["system", "user"]
    assert sent["reasoning_effort"] == "low"


def test_fields_an_api_rejects_are_dropped_and_remembered():
    rejected = FakeResponse(400, text="Unknown field reasoning_effort")
    client, http = client_for("gemini", rejected, answer("ok"), answer("ok"))
    assert client.chat("s", "u") == "ok"
    assert "reasoning_effort" not in http.sent[1]
    client.chat("s", "u")
    assert "reasoning_effort" not in http.sent[2]  # not tried again


def test_newer_apis_that_rename_max_tokens():
    renamed = FakeResponse(400, text="Unsupported parameter: use max_completion_tokens instead")
    client, http = client_for("openai", renamed, answer("ok"), model="some-model", OPENAI_API_KEY="k")
    assert client.chat("s", "u", max_tokens=50) == "ok"
    assert http.sent[1]["max_completion_tokens"] == 50
    assert "max_tokens" not in http.sent[1]


@pytest.mark.parametrize(("status", "says"), [(401, "key was rejected"), (404, "ai models"), (429, "rate limit")])
def test_errors_say_what_to_check(status, says):
    client, _ = client_for("gemini", FakeResponse(status, text="nope"))
    with pytest.raises(ai.AiError, match=says):
        client.chat("s", "u")


def test_an_empty_answer_is_an_error_not_a_blank_comment():
    client, _ = client_for("gemini", answer("<think>all my tokens went here"))
    with pytest.raises(ai.AiError, match="empty answer"):
        client.chat("s", "u")


def test_tier3_shows_both_photos_and_only_accepts_a_listed_move():
    import chess
    import numpy as np

    board = chess.Board()
    e4, d4 = chess.Move.from_uci("e2e4"), chess.Move.from_uci("d2d4")
    photo = np.zeros((8, 8, 3), np.uint8)

    client, http = client_for("gemini", answer("e2e4."))
    assert LlmJudge(client).choose(board, photo, photo, [e4, d4], "White is at the bottom.") == e4
    parts = http.sent[0]["messages"][1]["content"]
    assert [p["type"] for p in parts] == ["image_url", "image_url", "text"]
    assert parts[0]["image_url"]["url"].startswith("data:image/jpeg;base64,")

    client, _ = client_for("gemini", answer("g1f3"))  # legal, but not one of the candidates
    assert LlmJudge(client).choose(board, photo, photo, [e4, d4], "") is None
    assert not LlmJudge(None).available
