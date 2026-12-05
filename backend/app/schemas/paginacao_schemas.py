"""Envelope de paginacao: {"items": [], "total": 0, "page": 1, "page_size": 12}."""
from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int
