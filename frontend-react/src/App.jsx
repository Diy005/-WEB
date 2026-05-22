import { useEffect, useMemo, useState } from "react";
import { clusterNews, fetchNews, parseNews, searchNews } from "./api";

export default function App() {
  const [news, setNews] = useState([]);
  const [baseNews, setBaseNews] = useState([]);
  const [searchValue, setSearchValue] = useState("");
  const [category, setCategory] = useState("");
  const [source, setSource] = useState("");
  const [clusterFilter, setClusterFilter] = useState("");
  const [clusters, setClusters] = useState(5);
  const [status, setStatus] = useState("");
  const [isSearching, setIsSearching] = useState(false);

  async function loadNews(currentFilters = {}) {
    const data = await fetchNews(currentFilters);
    setBaseNews(data);
    setNews(data);
  }

  useEffect(() => {
    loadNews().catch(() => setStatus("Ошибка загрузки новостей"));
  }, []);

  const sourceOptions = useMemo(
    () => [...new Set(news.map((item) => item.source))].sort(),
    [news]
  );
  const categoryOptions = useMemo(
    () => [...new Set(news.map((item) => item.category).filter(Boolean))].sort(),
    [news]
  );
  const clusterOptions = useMemo(
    () =>
      [...new Set(news.map((item) => item.cluster_id).filter((item) => item !== null))]
        .map((item) => String(item))
        .sort((a, b) => Number(a) - Number(b)),
    [news]
  );
  const displayedNews = useMemo(() => {
    if (!clusterFilter) return news;
    return news.filter((item) => String(item.cluster_id) === clusterFilter);
  }, [news, clusterFilter]);

  async function handleParse() {
    setStatus("Парсинг выполняется...");
    try {
      const result = await parseNews();
      setStatus(`Добавлено: ${result.inserted}, всего получено: ${result.total_parsed}`);
      setIsSearching(false);
      await loadNews({ source, category });
    } catch {
      setStatus("Не удалось выполнить парсинг");
    }
  }

  async function handleCluster() {
    setStatus("Кластеризация выполняется...");
    try {
      const result = await clusterNews(clusters);
      setStatus(`Обновлено новостей: ${result.updated}, кластеров: ${result.n_clusters}`);
      setIsSearching(false);
      await loadNews({ source, category });
    } catch {
      setStatus("Не удалось выполнить кластеризацию");
    }
  }

  async function handleSearch() {
    if (!searchValue.trim()) {
      setIsSearching(false);
      loadNews({ source, category }).catch(() => setStatus("Ошибка загрузки"));
      return;
    }
    try {
      const results = await searchNews(searchValue);
      setNews(results);
      setIsSearching(true);
      setStatus(`Найдено результатов: ${results.length}`);
    } catch {
      setStatus("Ошибка поиска");
    }
  }

  async function handleFilterApply() {
    try {
      setIsSearching(false);
      await loadNews({ source, category });
      setStatus("Фильтры применены");
    } catch {
      setStatus("Ошибка фильтрации");
    }
  }

  function handleResetAll() {
    setSearchValue("");
    setSource("");
    setCategory("");
    setClusterFilter("");
    setIsSearching(false);
    setNews(baseNews);
    setStatus("Фильтры и поиск сброшены");
  }

  function formatDate(value) {
    return new Date(value).toLocaleString("ru-RU");
  }

  return (
    <main className="container">
      <h1>Система агрегации новостей</h1>
      <p className="status">{status || "Готово к работе"}</p>
      <div className="summary">
        <span>Новостей в выдаче: {displayedNews.length}</span>
        <span>Источников: {sourceOptions.length}</span>
        <span>Категорий: {categoryOptions.length}</span>
      </div>

      <section className="controls">
        <button onClick={handleParse}>Запустить парсинг</button>
        <input
          type="number"
          min="2"
          max="20"
          value={clusters}
          onChange={(e) => setClusters(e.target.value)}
        />
        <button onClick={handleCluster}>Кластеризовать</button>
        <button className="secondary" onClick={handleResetAll}>
          Сбросить всё
        </button>
      </section>

      <section className="filters">
        <input
          value={searchValue}
          onChange={(e) => setSearchValue(e.target.value)}
          placeholder="Поиск по тексту"
          onKeyDown={(e) => {
            if (e.key === "Enter") handleSearch();
          }}
        />
        <button onClick={handleSearch}>Искать</button>
        <select value={source} onChange={(e) => setSource(e.target.value)}>
          <option value="">Все источники</option>
          {sourceOptions.map((item) => (
            <option key={item} value={item}>
              {item}
            </option>
          ))}
        </select>
        <select value={category} onChange={(e) => setCategory(e.target.value)}>
          <option value="">Все категории</option>
          {categoryOptions.map((item) => (
            <option key={item} value={item}>
              {item}
            </option>
          ))}
        </select>
        <select value={clusterFilter} onChange={(e) => setClusterFilter(e.target.value)}>
          <option value="">Все кластеры</option>
          {clusterOptions.map((item) => (
            <option key={item} value={item}>
              Кластер {item}
            </option>
          ))}
        </select>
        <button onClick={handleFilterApply}>Применить фильтры</button>
      </section>

      <section className="chips">
        {["политика", "экономика", "технологии", "спорт", "здоровье", "прочее"].map((item) => (
          <button
            key={item}
            className={`chip ${category === item ? "chip-active" : ""}`}
            onClick={() => setCategory(item)}
          >
            {item}
          </button>
        ))}
      </section>

      <section className="news-list">
        {displayedNews.map((item) => (
          <article key={item.id} className="news-card">
            <h3>{item.title}</h3>
            <div className="meta">
              <span>Источник: {item.source}</span>
              <span>Категория: {item.category || "прочее"}</span>
              <span>Кластер: {item.cluster_id ?? "не назначен"}</span>
              <span>Дата: {formatDate(item.date)}</span>
            </div>
            <p>{item.content}</p>
            <div className="card-actions">
              {item.url ? (
                <a href={item.url} target="_blank" rel="noopener noreferrer">
                  Перейти на сайт источника
                </a>
              ) : (
                <span className="muted">Ссылка на оригинал отсутствует</span>
              )}
              {isSearching && typeof item.score === "number" ? (
                <span className="score">Релевантность: {item.score.toFixed(3)}</span>
              ) : null}
            </div>
          </article>
        ))}
      </section>
    </main>
  );
}
