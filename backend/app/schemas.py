from __future__ import annotations

from pydantic import BaseModel, Field


class Card(BaseModel):
    id: str
    title: str
    details: str


class Column(BaseModel):
    id: str
    title: str
    cardIds: list[str]


class BoardData(BaseModel):
    columns: list[Column]
    cards: dict[str, Card]


class ColumnCreate(BaseModel):
    title: str


class ColumnUpdate(BaseModel):
    title: str


class CardCreate(BaseModel):
    columnId: str
    title: str
    details: str = "No details yet."


class CardUpdate(BaseModel):
    title: str | None = None
    details: str | None = None
    columnId: str | None = None
    position: int | None = None


class Message(BaseModel):
    role: str
    content: str


class AIRequest(BaseModel):
    message: str
    history: list[Message] = Field(default_factory=list)


class AIResponse(BaseModel):
    message: str
    board: BoardData | None = None
