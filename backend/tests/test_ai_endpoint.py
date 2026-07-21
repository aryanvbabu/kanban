import json

from fastapi.testclient import TestClient

from app.db import get_board_data, init_db, replace_board_data
from app.main import app

init_db()

client = TestClient(app)
auth_headers = {"X-User": "user"}


def test_ai_board_updates_board(monkeypatch) -> None:
    original_board = get_board_data("user-1")
    board = original_board.model_copy(deep=True)
    board.columns[0].title = "AI Updated"

    def fake_call(_: object) -> str:
        return json.dumps({"message": "AI Updated", "board": board.model_dump()})

    monkeypatch.setattr("app.main.call_openrouter", fake_call)

    response = client.post(
        "/api/ai/board",
        headers=auth_headers,
        json={"message": "Update first column title", "history": []},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["message"] == "AI Updated"
    assert payload["board"]["columns"][0]["title"] == "AI Updated"
    replace_board_data("user-1", original_board)


def test_ai_board_backfills_missing_card_definitions(monkeypatch) -> None:
    original_board = get_board_data("user-1")
    board = original_board.model_copy(deep=True)
    board.cards = {}

    def fake_call(_: object) -> str:
        return json.dumps({"message": "Normalized", "board": board.model_dump()})

    monkeypatch.setattr("app.main.call_openrouter", fake_call)

    response = client.post(
        "/api/ai/board",
        headers=auth_headers,
        json={"message": "Do something", "history": []},
    )
    assert response.status_code == 200
    payload = response.json()
    first_card_id = payload["board"]["columns"][0]["cardIds"][0]
    assert first_card_id in payload["board"]["cards"]
    replace_board_data("user-1", original_board)
