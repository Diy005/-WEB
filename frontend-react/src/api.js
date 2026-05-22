const API_BASE =
  import.meta.env.VITE_API_BASE || "http://127.0.0.1:8021";

export async function parseNews() {
  const response = await fetch(`${API_BASE}/parse`, { method: "POST" });
  if (!response.ok) throw new Error("Ошибка запроса парсинга");
  return response.json();
}

export async function clusterNews(nClusters) {
  const response = await fetch(`${API_BASE}/cluster`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ n_clusters: Number(nClusters) })
  });
  if (!response.ok) throw new Error("Ошибка запроса кластеризации");
  return response.json();
}

export async function fetchNews(filters = {}) {
  const params = new URLSearchParams(filters);
  const response = await fetch(`${API_BASE}/news?${params.toString()}`);
  if (!response.ok) throw new Error("Ошибка запроса новостей");
  return response.json();
}

export async function searchNews(query) {
  const response = await fetch(`${API_BASE}/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, top_k: 20 })
  });
  if (!response.ok) throw new Error("Ошибка запроса поиска");
  return response.json();
}
