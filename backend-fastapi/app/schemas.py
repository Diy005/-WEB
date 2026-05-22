from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class NewsOut(BaseModel):
    id: int
    title: str
    content: str
    source: str
    date: datetime
    cluster_id: Optional[int] = None
    category: str = ""
    url: str = ""


class ParseResponse(BaseModel):
    inserted: int
    total_parsed: int


class ClusterRequest(BaseModel):
    n_clusters: int = Field(default=5, ge=2, le=20, description="Количество кластеров (от 2 до 20)")


class ClusterResponse(BaseModel):
    updated: int
    n_clusters: int


class SearchRequest(BaseModel):
    query: str = Field(min_length=2, description="Поисковый запрос")
    top_k: int = Field(default=10, ge=1, le=100, description="Максимальное количество результатов")
