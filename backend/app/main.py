from pathlib import Path
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from .ai import OpenRouterError, build_prompt, call_openrouter, parse_ai_response
from .db import get_board_data, init_db, replace_board_data
from .schemas import (
    AIRequest,
    AIResponse,
    BoardData,
    Card,
    CardCreate,
    CardUpdate,
    Column,
    ColumnCreate,
    ColumnUpdate,
)

@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(lifespan=lifespan)


def require_user(x_user: str | None = Header(default=None, alias="X-User")) -> str:
    if x_user != "user":
        raise HTTPException(status_code=401, detail="Unauthorized")
    return "user-1"


def _new_id(prefix: str) -> str:
    return f"{prefix}-{uuid4().hex[:8]}"


def _find_column(board: BoardData, column_id: str) -> Column | None:
    return next((column for column in board.columns if column.id == column_id), None)


def _find_column_for_card(board: BoardData, card_id: str) -> Column | None:
    return next(
        (column for column in board.columns if card_id in column.cardIds), None
    )


def _normalize_ai_board(current: BoardData, proposed: BoardData) -> BoardData:
    normalized_columns: list[Column] = []
    seen_card_ids: set[str] = set()

    for column in proposed.columns:
        next_card_ids: list[str] = []
        for card_id in column.cardIds:
            if card_id in seen_card_ids:
                continue
            if card_id in proposed.cards or card_id in current.cards:
                next_card_ids.append(card_id)
                seen_card_ids.add(card_id)
        normalized_columns.append(
            Column(id=column.id, title=column.title, cardIds=next_card_ids)
        )

    normalized_cards: dict[str, Card] = {}
    for card_id in seen_card_ids:
        normalized_cards[card_id] = proposed.cards.get(card_id) or current.cards[card_id]

    return BoardData(columns=normalized_columns, cards=normalized_cards)


@app.get("/api/health")
def health_check() -> JSONResponse:
    return JSONResponse({"status": "ok"})


@app.get("/api/sample")
def sample_payload() -> JSONResponse:
    return JSONResponse(
        {"message": "Hello from FastAPI", "next": "Replace with Kanban APIs"}
    )


@app.get("/api/ai/ping")
def ping_ai() -> JSONResponse:
    try:
        reply = call_openrouter(
            build_prompt(
                board=get_board_data("user-1"),
                history=[],
                message="What is 2+2?",
            )
        )
        return JSONResponse({"reply": reply})
    except OpenRouterError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.post("/api/ai/board", response_model=AIResponse)
def ai_board_update(
    payload: AIRequest, user_id: str = Depends(require_user)
) -> AIResponse:
    board = get_board_data(user_id)
    try:
        content = call_openrouter(build_prompt(board, payload.history, payload.message))
        ai_response = parse_ai_response(content)
    except OpenRouterError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    if ai_response.board:
        normalized_board = _normalize_ai_board(board, ai_response.board)
        replace_board_data(user_id, normalized_board)
        ai_response.board = get_board_data(user_id)

    return ai_response


@app.get("/api/board", response_model=BoardData)
def read_board(user_id: str = Depends(require_user)) -> BoardData:
    return get_board_data(user_id)


@app.put("/api/board", response_model=BoardData)
def update_board(payload: BoardData, user_id: str = Depends(require_user)) -> BoardData:
    replace_board_data(user_id, payload)
    return get_board_data(user_id)


@app.post("/api/columns", response_model=BoardData)
def create_column(
    payload: ColumnCreate, user_id: str = Depends(require_user)
) -> BoardData:
    board = get_board_data(user_id)
    column_id = _new_id("col")
    board.columns.append(Column(id=column_id, title=payload.title, cardIds=[]))
    replace_board_data(user_id, board)
    return get_board_data(user_id)


@app.put("/api/columns/{column_id}", response_model=BoardData)
def update_column(
    column_id: str,
    payload: ColumnUpdate,
    user_id: str = Depends(require_user),
) -> BoardData:
    board = get_board_data(user_id)
    column = _find_column(board, column_id)
    if column is None:
        raise HTTPException(status_code=404, detail="Column not found.")
    column.title = payload.title
    replace_board_data(user_id, board)
    return get_board_data(user_id)


@app.delete("/api/columns/{column_id}", response_model=BoardData)
def delete_column(column_id: str, user_id: str = Depends(require_user)) -> BoardData:
    board = get_board_data(user_id)
    column = _find_column(board, column_id)
    if column is None:
        raise HTTPException(status_code=404, detail="Column not found.")
    removed_cards = set(column.cardIds)
    board.columns = [col for col in board.columns if col.id != column_id]
    board.cards = {
        card_id: card for card_id, card in board.cards.items() if card_id not in removed_cards
    }
    replace_board_data(user_id, board)
    return get_board_data(user_id)


@app.post("/api/cards", response_model=BoardData)
def create_card(payload: CardCreate, user_id: str = Depends(require_user)) -> BoardData:
    board = get_board_data(user_id)
    column = _find_column(board, payload.columnId)
    if column is None:
        raise HTTPException(status_code=404, detail="Column not found.")
    card_id = _new_id("card")
    board.cards[card_id] = Card(
        id=card_id,
        title=payload.title,
        details=payload.details or "No details yet.",
    )
    column.cardIds.append(card_id)
    replace_board_data(user_id, board)
    return get_board_data(user_id)


@app.put("/api/cards/{card_id}", response_model=BoardData)
def update_card(
    card_id: str, payload: CardUpdate, user_id: str = Depends(require_user)
) -> BoardData:
    board = get_board_data(user_id)
    card = board.cards.get(card_id)
    if card is None:
        raise HTTPException(status_code=404, detail="Card not found.")

    if payload.title is not None:
        card.title = payload.title
    if payload.details is not None:
        card.details = payload.details

    current_column = _find_column_for_card(board, card_id)
    if current_column is None:
        raise HTTPException(status_code=404, detail="Card column not found.")

    target_column = current_column
    if payload.columnId and payload.columnId != current_column.id:
        target_column = _find_column(board, payload.columnId)
        if target_column is None:
            raise HTTPException(status_code=404, detail="Target column not found.")
        current_column.cardIds = [
            existing_id for existing_id in current_column.cardIds if existing_id != card_id
        ]

    if card_id not in target_column.cardIds:
        target_column.cardIds.append(card_id)

    if payload.position is not None:
        next_ids = [existing_id for existing_id in target_column.cardIds if existing_id != card_id]
        insert_at = max(0, min(payload.position, len(next_ids)))
        next_ids.insert(insert_at, card_id)
        target_column.cardIds = next_ids

    replace_board_data(user_id, board)
    return get_board_data(user_id)


@app.delete("/api/cards/{card_id}", response_model=BoardData)
def delete_card(card_id: str, user_id: str = Depends(require_user)) -> BoardData:
    board = get_board_data(user_id)
    if card_id not in board.cards:
        raise HTTPException(status_code=404, detail="Card not found.")
    board.cards.pop(card_id, None)
    for column in board.columns:
        column.cardIds = [existing_id for existing_id in column.cardIds if existing_id != card_id]
    replace_board_data(user_id, board)
    return get_board_data(user_id)


static_dir = Path(__file__).resolve().parent / "static"
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
