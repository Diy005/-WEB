from datetime import datetime
from typing import Optional

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from .nlp import categorize_text, cluster_documents, search_news
from .parser import parse_all_sources
from .repository import insert_news, list_news, parse_db_datetime, update_clusters
from .schemas import (
    ClusterRequest,
    ClusterResponse,
    NewsOut,
    ParseResponse,
    SearchRequest,
)

# Основной API-сервис агрегации и аналитики новостей.
app = FastAPI(title="API агрегатора новостей", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _serialize(row: dict) -> NewsOut:
    # Приводим дату из БД к datetime для корректной сериализации.
    date_value = row["date"]
    if isinstance(date_value, str):
        date_value = parse_db_datetime(date_value)
    return NewsOut(
        id=row["id"],
        title=row["title"],
        content=row["content"],
        source=row["source"],
        date=date_value,
        cluster_id=row["cluster_id"],
        category=row.get("category", ""),
        url=row.get("url", ""),
    )


@app.post(
    "/parse",
    response_model=ParseResponse,
    summary="Запуск парсинга новостей",
    description="Собирает новости минимум из трех RSS-источников и сохраняет их в базу данных.",
)
def parse_news() -> ParseResponse:
    # Парсим источники и сразу присваиваем тематическую категорию.
    parsed_items = parse_all_sources()
    for item in parsed_items:
        item["category"] = categorize_text(f"{item['title']} {item['content']}")
    inserted = insert_news(parsed_items)
    return ParseResponse(inserted=inserted, total_parsed=len(parsed_items))


@app.post(
    "/cluster",
    response_model=ClusterResponse,
    summary="Кластеризация новостей",
    description="Выполняет TF-IDF векторизацию и группирует новости алгоритмом KMeans.",
)
def run_clustering(payload: ClusterRequest) -> ClusterResponse:
    # Выполняем кластеризацию всего набора новостей из хранилища.
    news_items = list_news(limit=1000)
    cluster_map = cluster_documents(news_items, payload.n_clusters)
    updated = update_clusters(cluster_map)
    return ClusterResponse(updated=updated, n_clusters=payload.n_clusters)


@app.get(
    "/news",
    response_model=list[NewsOut],
    summary="Получение списка новостей",
    description="Возвращает ленту новостей с возможностью фильтрации по источнику и категории.",
)
def get_news(
    source: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
) -> list[NewsOut]:
    # Фильтрация ленты по источнику и/или категории.
    items = list_news()
    if source:
        items = [n for n in items if n["source"].lower() == source.lower()]
    if category:
        items = [n for n in items if n["category"].lower() == category.lower()]
    return [_serialize(n) for n in items]


@app.post(
    "/search",
    summary="Поиск по новостям",
    description="Ищет релевантные новости по текстовому запросу на основе TF-IDF и cosine similarity.",
)
def search(payload: SearchRequest) -> list[dict]:
    # Полнотекстовый поиск по TF-IDF и cosine similarity.
    items = list_news(limit=1000)
    return search_news(items, payload.query, payload.top_k)


@app.get("/", summary="Проверка состояния сервиса", description="Возвращает служебный статус API.")
def health() -> dict:
    return {"status": "сервис_работает", "timestamp": datetime.utcnow().isoformat()}
