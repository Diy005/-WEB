import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import Generator

from .config import DJANGO_DB_PATH


@contextmanager
def get_conn() -> Generator[sqlite3.Connection, None, None]:
    conn = sqlite3.connect(DJANGO_DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def ensure_schema() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS news_news (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title VARCHAR(512) NOT NULL,
                content TEXT NOT NULL,
                source VARCHAR(128) NOT NULL,
                date DATETIME NOT NULL,
                cluster_id INTEGER NULL,
                category VARCHAR(64) NOT NULL DEFAULT '',
                url TEXT NOT NULL DEFAULT ''
            );
            """
        )
        columns = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(news_news)").fetchall()
        }
        if "url" not in columns:
            conn.execute("ALTER TABLE news_news ADD COLUMN url TEXT NOT NULL DEFAULT ''")
        conn.commit()


def insert_news(items: list[dict]) -> int:
    if not items:
        return 0
    ensure_schema()
    inserted = 0
    with get_conn() as conn:
        for item in items:
            exists = conn.execute(
                "SELECT id FROM news_news WHERE title = ? AND source = ?",
                (item["title"], item["source"]),
            ).fetchone()
            if exists:
                continue
            conn.execute(
                """
                INSERT INTO news_news (title, content, source, date, cluster_id, category, url)
                VALUES (?, ?, ?, ?, NULL, ?, ?)
                """,
                (
                    item["title"],
                    item["content"],
                    item["source"],
                    item["date"],
                    item.get("category", ""),
                    item.get("url", ""),
                ),
            )
            inserted += 1
        conn.commit()
    return inserted


def list_news(limit: int = 200) -> list[dict]:
    ensure_schema()
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT id, title, content, source, date, cluster_id, category, url
            FROM news_news
            ORDER BY date DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(r) for r in rows]


def update_clusters(cluster_map: dict[int, int]) -> int:
    if not cluster_map:
        return 0
    with get_conn() as conn:
        for news_id, cluster_id in cluster_map.items():
            conn.execute(
                "UPDATE news_news SET cluster_id = ? WHERE id = ?",
                (cluster_id, news_id),
            )
        conn.commit()
    return len(cluster_map)


def parse_db_datetime(value: str) -> datetime:
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
