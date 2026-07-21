from __future__ import annotations

import json
import os
from typing import Optional

import httpx
from pydantic import ValidationError

from .schemas import AIResponse, BoardData, Message

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL_NAME = "openai/gpt-oss-120b"


class OpenRouterError(RuntimeError):
    pass


def _build_schema() -> dict:
    return {
        "name": "kanban_update",
        "schema": {
            "type": "object",
            "properties": {
                "message": {"type": "string"},
                "board": {
                    "type": ["object", "null"],
                    "properties": {
                        "columns": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "id": {"type": "string"},
                                    "title": {"type": "string"},
                                    "cardIds": {
                                        "type": "array",
                                        "items": {"type": "string"},
                                    },
                                },
                                "required": ["id", "title", "cardIds"],
                            },
                        },
                        "cards": {
                            "type": "object",
                            "additionalProperties": {
                                "type": "object",
                                "properties": {
                                    "id": {"type": "string"},
                                    "title": {"type": "string"},
                                    "details": {"type": "string"},
                                },
                                "required": ["id", "title", "details"],
                            },
                        },
                    },
                    "required": ["columns", "cards"],
                },
            },
            "required": ["message"],
        },
    }


def call_openrouter(
    messages: list[Message], client: Optional[httpx.Client] = None
) -> str:
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise OpenRouterError("OPENROUTER_API_KEY is not set.")

    close_client = False
    if client is None:
        client = httpx.Client(timeout=30.0)
        close_client = True

    try:
        response = client.post(
            OPENROUTER_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost",
                "X-Title": "Kanban MVP",
            },
            json={
                "model": MODEL_NAME,
                "messages": [message.model_dump() for message in messages],
                "response_format": {
                    "type": "json_schema",
                    "json_schema": _build_schema(),
                },
            },
        )
        response.raise_for_status()
        payload = response.json()
        return payload["choices"][0]["message"]["content"]
    except (httpx.HTTPError, KeyError, IndexError, TypeError) as exc:
        raise OpenRouterError("OpenRouter request failed.") from exc
    finally:
        if close_client:
            client.close()


def parse_ai_response(content: str) -> AIResponse:
    try:
        data = json.loads(content)
    except json.JSONDecodeError as exc:
        raise OpenRouterError("AI response was not valid JSON.") from exc

    try:
        return AIResponse.model_validate(data)
    except ValidationError as exc:
        raise OpenRouterError("AI response did not match schema.") from exc


def build_prompt(board: BoardData, history: list[Message], message: str) -> list[Message]:
    system_prompt = (
        "You are a Kanban assistant. You receive the board JSON and a user message. "
        "Reply with JSON only using the schema. If no changes are needed, omit the board."
    )
    board_payload = board.model_dump()
    context = json.dumps({"board": board_payload, "history": [h.model_dump() for h in history]})
    return [
        Message(role="system", content=system_prompt),
        Message(role="user", content=context),
        Message(role="user", content=message),
    ]
