import re

from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

RUSSIAN_STOP_WORDS = {
    "и", "в", "во", "не", "что", "он", "на", "я", "с", "со", "как", "а", "то", "все",
    "она", "так", "его", "но", "да", "ты", "к", "у", "же", "вы", "за", "бы", "по",
    "только", "ее", "мне", "было", "вот", "от", "меня", "еще", "нет", "о", "из", "ему",
    "теперь", "когда", "даже", "ну", "вдруг", "ли", "если", "уже", "или", "ни", "быть",
    "был", "него", "до", "вас", "нибудь", "опять", "уж", "вам", "ведь", "там", "потом",
    "себя", "ничего", "ей", "может", "они", "тут", "где", "есть", "надо", "ней", "для",
    "мы", "тебя", "их", "чем", "была", "сам", "чтоб", "без", "будто", "чего", "раз",
    "тоже", "себе", "под", "будет", "ж", "тогда", "кто", "этот", "того", "потому",
    "этого", "какой", "совсем", "ним", "здесь", "этом", "один", "почти", "мой", "тем",
    "чтобы", "нее", "сейчас", "были", "куда", "зачем", "всех", "никогда", "можно",
    "при", "наконец", "два", "об", "другой", "хоть", "после", "над", "больше", "тот",
}

CATEGORY_KEYWORDS = {
    "политика": {"выборы", "правительство", "президент", "парламент", "министр", "госдума"},
    "экономика": {"рынок", "инфляция", "экономика", "торговля", "акции", "банк", "рубль"},
    "технологии": {"технологии", "ии", "искусственный", "софт", "кибер", "чип", "стартап"},
    "спорт": {"футбол", "теннис", "баскетбол", "олимпиада", "матч", "лига", "хоккей"},
    "здоровье": {"здоровье", "болезнь", "больница", "вакцина", "медицина", "врач"},
}


def clean_text(text: str) -> str:
    # Нормализуем текст: нижний регистр, удаление ссылок и спецсимволов.
    text = text.lower()
    text = re.sub(r"http\S+|www\.\S+", " ", text)
    text = re.sub(r"[^a-zA-Zа-яА-ЯёЁ0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def tokenize(text: str) -> list[str]:
    stopwords = set(ENGLISH_STOP_WORDS).union(RUSSIAN_STOP_WORDS)
    return [tok for tok in clean_text(text).split() if tok not in stopwords and len(tok) > 2]


def normalize_for_vectorizer(text: str) -> str:
    # Готовим строку для TF-IDF в формате "токен токен токен".
    return " ".join(tokenize(text))


def cluster_documents(news_items: list[dict], n_clusters: int) -> dict[int, int]:
    # KMeans возвращает номер кластера для каждой новости.
    if len(news_items) < n_clusters:
        n_clusters = max(2, min(len(news_items), n_clusters))
    if len(news_items) < 2:
        return {}

    docs = [normalize_for_vectorizer(f"{n['title']} {n['content']}") for n in news_items]
    vectorizer = TfidfVectorizer()
    matrix = vectorizer.fit_transform(docs)
    model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = model.fit_predict(matrix)
    return {news_items[idx]["id"]: int(label) for idx, label in enumerate(labels)}


def categorize_text(text: str) -> str:
    tokens = set(tokenize(text))
    best_category = "прочее"
    best_score = 0
    for category, keywords in CATEGORY_KEYWORDS.items():
        score = len(tokens.intersection(keywords))
        if score > best_score:
            best_category = category
            best_score = score
    return best_category


def search_news(news_items: list[dict], query: str, top_k: int = 10) -> list[dict]:
    # Поиск релевантных новостей на основе косинусной близости TF-IDF векторов.
    if not news_items:
        return []
    corpus = [normalize_for_vectorizer(f"{n['title']} {n['content']}") for n in news_items]
    vectorizer = TfidfVectorizer()
    matrix = vectorizer.fit_transform(corpus)
    query_vector = vectorizer.transform([normalize_for_vectorizer(query)])
    scores = cosine_similarity(query_vector, matrix).flatten()
    indexed_scores = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)
    results: list[dict] = []
    for idx, score in indexed_scores[:top_k]:
        if score <= 0:
            continue
        row = dict(news_items[idx])
        row["score"] = float(score)
        results.append(row)
    return results
