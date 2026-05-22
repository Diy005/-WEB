from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from xml.etree import ElementTree

import requests
from bs4 import BeautifulSoup

RSS_SOURCES = [
    ("РИА Новости", "https://ria.ru/export/rss2/archive/index.xml"),
    ("Lenta.ru", "https://lenta.ru/rss/news"),
    ("Газета.Ru", "https://www.gazeta.ru/export/rss/lenta.xml"),
    ("Коммерсантъ", "https://www.kommersant.ru/RSS/news.xml"),
    ("ТАСС", "https://tass.ru/rss/v2.xml"),
    ("RT на русском", "https://russian.rt.com/rss"),
]


def _parse_rss(url: str, source_name: str, timeout: int = 15) -> list[dict]:
    # Загружаем RSS-ленту и извлекаем ключевые поля публикации.
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    root = ElementTree.fromstring(response.content)
    items: list[dict] = []

    for item in root.findall(".//item")[:30]:
        title = (item.findtext("title") or "").strip()
        description = (item.findtext("description") or "").strip()
        link = (item.findtext("link") or "").strip()
        pub_date_raw = (item.findtext("pubDate") or "").strip()
        if not title:
            continue
        dt = datetime.now(timezone.utc)
        if pub_date_raw:
            try:
                dt = parsedate_to_datetime(pub_date_raw).astimezone(timezone.utc)
            except (TypeError, ValueError):
                pass
        text = BeautifulSoup(description, "html.parser").get_text(" ", strip=True)
        items.append(
            {
                "title": title,
                "content": text or title,
                "source": source_name,
                "date": dt.isoformat(),
                "url": link,
            }
        )
    return items


def parse_all_sources() -> list[dict]:
    # Последовательно обходим источники; сбои одного источника не прерывают процесс.
    all_items: list[dict] = []
    for source_name, url in RSS_SOURCES:
        try:
            all_items.extend(_parse_rss(url, source_name))
        except requests.RequestException:
            continue
    return all_items
