from fastapi.testclient import TestClient

from app.db import get_board_data, init_db, replace_board_data
from app.main import app

init_db()

client = TestClient(app)
auth_headers = {"X-User": "user"}


def test_health_check() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_sample_payload() -> None:
    response = client.get("/api/sample")
    assert response.status_code == 200
    assert response.json()["message"] == "Hello from FastAPI"


def test_board_requires_auth() -> None:
    response = client.get("/api/board")
    assert response.status_code == 401


def test_board_round_trip() -> None:
    response = client.get("/api/board", headers=auth_headers)
    assert response.status_code == 200
    board = response.json()
    assert board["columns"]
    assert board["cards"]

    board["columns"][0]["title"] = "Updated"
    update = client.put("/api/board", headers=auth_headers, json=board)
    assert update.status_code == 200
    assert update.json()["columns"][0]["title"] == "Updated"


def test_column_crud() -> None:
    original_board = get_board_data("user-1")
    try:
        create = client.post(
            "/api/columns", headers=auth_headers, json={"title": "New Column"}
        )
        assert create.status_code == 200
        created_board = create.json()
        new_column = next(
            column for column in created_board["columns"] if column["title"] == "New Column"
        )

        update = client.put(
            f"/api/columns/{new_column['id']}",
            headers=auth_headers,
            json={"title": "Updated Column"},
        )
        assert update.status_code == 200
        assert any(
            column["title"] == "Updated Column"
            for column in update.json()["columns"]
        )

        deleted = client.delete(
            f"/api/columns/{new_column['id']}", headers=auth_headers
        )
        assert deleted.status_code == 200
        assert all(
            column["id"] != new_column["id"] for column in deleted.json()["columns"]
        )
    finally:
        replace_board_data("user-1", original_board)


def test_card_crud() -> None:
    original_board = get_board_data("user-1")
    try:
        base_board = client.get("/api/board", headers=auth_headers).json()
        first_column_id = base_board["columns"][0]["id"]
        second_column_id = base_board["columns"][1]["id"]

        create = client.post(
            "/api/cards",
            headers=auth_headers,
            json={
                "columnId": first_column_id,
                "title": "New Card",
                "details": "Created in test.",
            },
        )
        assert create.status_code == 200
        created_board = create.json()
        created_card_id = next(
            card_id
            for card_id, card in created_board["cards"].items()
            if card["title"] == "New Card"
        )
        assert created_card_id in next(
            column["cardIds"]
            for column in created_board["columns"]
            if column["id"] == first_column_id
        )

        update = client.put(
            f"/api/cards/{created_card_id}",
            headers=auth_headers,
            json={"title": "Updated Card", "columnId": second_column_id, "position": 0},
        )
        assert update.status_code == 200
        updated_board = update.json()
        assert updated_board["cards"][created_card_id]["title"] == "Updated Card"
        assert created_card_id in next(
            column["cardIds"]
            for column in updated_board["columns"]
            if column["id"] == second_column_id
        )

        deleted = client.delete(
            f"/api/cards/{created_card_id}", headers=auth_headers
        )
        assert deleted.status_code == 200
        assert created_card_id not in deleted.json()["cards"]
    finally:
        replace_board_data("user-1", original_board)
