import httpx
import pytest

from app.ai import OpenRouterError, call_openrouter, parse_ai_response
from app.schemas import Message


def test_call_openrouter_returns_message(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200, json={"choices": [{"message": {"content": "{\"message\":\"ok\"}"}}]}
        )

    transport = httpx.MockTransport(handler)
    client = httpx.Client(transport=transport)

    response = call_openrouter([Message(role="user", content="Ping")], client=client)
    assert response == "{\"message\":\"ok\"}"


def test_call_openrouter_requires_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)

    with pytest.raises(OpenRouterError):
        call_openrouter([Message(role="user", content="Ping")])


def test_parse_ai_response() -> None:
    parsed = parse_ai_response("{\"message\": \"Done\"}")
    assert parsed.message == "Done"
