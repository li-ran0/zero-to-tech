from typing import Literal

from pydantic import BaseModel, Field


class ItemIn(BaseModel):
    kind: Literal["url", "text"]
    url: str | None = Field(default=None, max_length=2000)
    text: str | None = None


class ItemOut(BaseModel):
    id: int
    kind: str
    url: str | None
    title: str | None
    summary: str | None
    status: str
    error: str | None
    created_at: str