"""Tests for T-12: the AI model connection (DeepSeek). Only the test marked live calls the real API."""

from types import SimpleNamespace

import anthropic
import httpx2
import pytest

from edumind import config
from edumind.errors import EduMindError
from edumind.models import LLMResponse
from edumind.rag import llm

REQUEST = httpx2.Request("POST", "https://api.deepseek.com/anthropic/v1/messages")


def _status_error(cls: type, status: int) -> Exception:
    """Build one of the SDK's HTTP status errors (for example RateLimitError)."""
    return cls("error", response=httpx2.Response(status, request=REQUEST), body=None)


class FakeClient:
    """Stands in for anthropic.Anthropic: records the call and replies or raises."""

    def __init__(self, text: str = "Hello", error: Exception | None = None) -> None:
        self.text = text
        self.error = error
        self.calls: list[dict] = []
        self.cache_read: int | None = None
        self.messages = SimpleNamespace(create=self._create)

    def _create(self, **kwargs) -> SimpleNamespace:
        """Fake messages.create()."""
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        return SimpleNamespace(
            stop_reason="end_turn",
            content=[SimpleNamespace(type="text", text=self.text)],
            usage=SimpleNamespace(
                input_tokens=10, output_tokens=5, cache_read_input_tokens=self.cache_read
            ),
        )


def _use(monkeypatch: pytest.MonkeyPatch, client: FakeClient) -> FakeClient:
    """Make ask_llm use the fake client."""
    monkeypatch.setattr(llm, "_get_client", lambda: client)
    return client


def test_success_returns_llm_response(monkeypatch: pytest.MonkeyPatch) -> None:
    """A normal reply becomes an LLMResponse with the text and token counts."""
    _use(monkeypatch, FakeClient("Hello"))
    reply = llm.ask_llm("sys", [{"role": "user", "content": "Hi"}])
    assert reply == LLMResponse("Hello", 10, 5, config.llm_model())


def test_cached_tokens_count_as_input(monkeypatch: pytest.MonkeyPatch) -> None:
    """DeepSeek reports cache hits separately; they are added to input_tokens."""
    client = _use(monkeypatch, FakeClient("Hello"))
    client.cache_read = 7
    reply = llm.ask_llm("sys", [{"role": "user", "content": "Hi"}])
    assert reply.input_tokens == 17


def test_request_reaches_client_and_model_override(monkeypatch: pytest.MonkeyPatch) -> None:
    """system and messages are passed unchanged; model defaults to config and can be overridden."""
    client = _use(monkeypatch, FakeClient())
    messages = [{"role": "user", "content": "Hi"}]
    llm.ask_llm("my system", messages)
    llm.ask_llm("my system", messages, model="deepseek-v4-pro")
    assert client.calls[0]["system"] == "my system"
    assert client.calls[0]["messages"] == messages
    assert client.calls[0]["model"] == config.llm_model()
    assert client.calls[1]["model"] == "deepseek-v4-pro"


def test_thinking_on_by_default_and_off_when_asked(monkeypatch: pytest.MonkeyPatch) -> None:
    """Normal calls send the effort setting; think=False turns DeepSeek's thinking off instead."""
    client = _use(monkeypatch, FakeClient())
    llm.ask_llm("sys", [{"role": "user", "content": "Hi"}])
    llm.ask_llm("sys", [{"role": "user", "content": "Hi"}], think=False)
    assert client.calls[0]["output_config"] == {"effort": config.LLM_EFFORT}
    assert "thinking" not in client.calls[0]
    assert client.calls[1]["thinking"] == {"type": "disabled"}
    assert "output_config" not in client.calls[1]


def test_authentication_error_message(monkeypatch: pytest.MonkeyPatch) -> None:
    """A bad API key gives the friendly key message."""
    _use(monkeypatch, FakeClient(error=_status_error(anthropic.AuthenticationError, 401)))
    with pytest.raises(EduMindError) as info:
        llm.ask_llm("sys", [{"role": "user", "content": "Hi"}])
    assert info.value.user_message == "The DeepSeek API key is missing or invalid. Check your .env file."


def test_rate_limit_error_message(monkeypatch: pytest.MonkeyPatch) -> None:
    """A rate limit gives the 'DeepSeek is busy' message."""
    _use(monkeypatch, FakeClient(error=_status_error(anthropic.RateLimitError, 429)))
    with pytest.raises(EduMindError) as info:
        llm.ask_llm("sys", [{"role": "user", "content": "Hi"}])
    assert info.value.user_message == "DeepSeek is busy right now (rate limit). Wait a minute and try again."


def test_connection_error_message(monkeypatch: pytest.MonkeyPatch) -> None:
    """No internet gives the connection message."""
    _use(monkeypatch, FakeClient(error=anthropic.APIConnectionError(request=REQUEST)))
    with pytest.raises(EduMindError) as info:
        llm.ask_llm("sys", [{"role": "user", "content": "Hi"}])
    assert info.value.user_message == "Can't reach DeepSeek. Check your internet connection."


def test_missing_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """With no DEEPSEEK_API_KEY, ask_llm raises the missing-key message."""
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    llm._get_client.cache_clear()
    try:
        with pytest.raises(EduMindError) as info:
            llm.ask_llm("sys", [{"role": "user", "content": "Hi"}])
    finally:
        llm._get_client.cache_clear()
    assert info.value.user_message == (
        "The DeepSeek API key is missing. Add DEEPSEEK_API_KEY to your .env file."
    )


@pytest.mark.live
def test_live_call_says_ok() -> None:
    """Real call to DeepSeek (costs a fraction of a cent)."""
    llm._get_client.cache_clear()
    reply = llm.ask_llm(
        "You are a helpful assistant.",
        [{"role": "user", "content": "Reply with exactly the word OK."}],
    )
    assert "OK" in reply.text
