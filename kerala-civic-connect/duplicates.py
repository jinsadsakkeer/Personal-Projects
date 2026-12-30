"""Spot a likely repeat of an open complaint in the same district."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def find(text, rows, threshold=0.6):
    if not rows:
        return None
    v = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4))
    m = v.fit_transform([r["text"] for r in rows] + [text])
    scores = cosine_similarity(m[-1], m[:-1])[0]
    best = scores.argmax()
    return rows[best]["id"] if scores[best] >= threshold else None
