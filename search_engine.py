
from rank_bm25 import BM25Okapi
from preprocessing import preprocess_text, expand_context_tokens


class EnhancedSearchEngine:
    """
    Hybrid retrieval for the MVP:
    1. Context-aware BM25 score.
    2. Direct phrase/keyword match boost.
    3. Field weighting: title and category are more important than body text.
    This is still explainable for class presentation but more useful than plain BM25.
    """

    def __init__(self, dataframe):
        self.df = dataframe.copy()
        self.bm25 = None
        self.index_corpus = []

    def build_index(self):
        corpus = []
        for _, row in self.df.iterrows():
            title = str(row.get("title", ""))
            category = str(row.get("category", ""))
            language = str(row.get("language", ""))
            content = str(row.get("content", ""))

            weighted_text = (
                f"{title} {title} {title} "
                f"{category} {category} "
                f"{language} "
                f"{content}"
            )
            corpus.append(preprocess_text(weighted_text, row.get("language", None), expand_context=True))

        self.index_corpus = corpus
        self.bm25 = BM25Okapi(corpus) if corpus else None

    def _direct_match_boost(self, query, row):
        q = str(query).lower().strip()
        title = str(row.get("title", "")).lower()
        category = str(row.get("category", "")).lower()
        language = str(row.get("language", "")).lower()
        content = str(row.get("content", "")).lower()

        boost = 0.0

        if q and q in title:
            boost += 8.0
        if q and q in category:
            boost += 5.0
        if q and q in language:
            boost += 4.0
        if q and q in content:
            boost += 3.0

        query_tokens = preprocess_text(query, expand_context=True)
        title_tokens = set(preprocess_text(title, expand_context=True))
        category_tokens = set(preprocess_text(category, expand_context=True))
        content_tokens = set(preprocess_text(content, expand_context=True))
        language_tokens = set(preprocess_text(language, expand_context=True))

        for token in query_tokens:
            if token in title_tokens:
                boost += 2.5
            if token in category_tokens:
                boost += 1.8
            if token in language_tokens:
                boost += 1.5
            if token in content_tokens:
                boost += 1.0

        return boost

    def search(self, query, language_filter="All Languages", top_k=5):
        if self.bm25 is None or self.df.empty:
            return []

        query_tokens = preprocess_text(query, expand_context=True)
        bm25_scores = self.bm25.get_scores(query_tokens)

        results = []
        for idx, bm25_score in enumerate(bm25_scores):
            row = self.df.iloc[idx].to_dict()

            if language_filter != "All Languages" and row.get("language") != language_filter:
                continue

            direct_boost = self._direct_match_boost(query, row)
            final_score = float(bm25_score) + direct_boost

            if final_score <= 0:
                continue

            content = str(row.get("content", ""))
            results.append({
                "id": row.get("id"),
                "title": row.get("title"),
                "language": row.get("language"),
                "category": row.get("category", "General"),
                "source": row.get("source", ""),
                "score": final_score,
                "bm25_score": float(bm25_score),
                "snippet": content[:420] + ("..." if len(content) > 420 else "")
            })

        return sorted(results, key=lambda x: x["score"], reverse=True)[:top_k]


# Backward compatible class name used in app.py
BM25SearchEngine = EnhancedSearchEngine
