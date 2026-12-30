"""Retrieval, ticket routing, answering and storage."""
import os, sqlite3
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.pipeline import make_pipeline

TRAIN = {
    "network": ["wifi not connecting", "internet is slow", "vpn disconnects", "router is down", "no network on laptop"],
    "account": ["forgot my password", "account is locked", "need folder access", "cannot sign in", "new user account"],
    "hardware": ["printer not printing", "screen is broken", "keyboard not working", "computer will not power on", "monitor no display"],
    "software": ["excel crashes", "application shows error", "install software", "update failed", "outlook freezes"],
}
classifier = make_pipeline(TfidfVectorizer(), LogisticRegression(C=10)).fit(
    [t for v in TRAIN.values() for t in v], [k for k, v in TRAIN.items() for _ in v])

def database():
    db = sqlite3.connect(os.getenv("DB_PATH", "helpdesk.db"))
    db.executescript("""
        CREATE TABLE IF NOT EXISTS chunks(source TEXT, text TEXT);
        CREATE TABLE IF NOT EXISTS history(question TEXT, answer TEXT, source TEXT);
        CREATE TABLE IF NOT EXISTS tickets(id INTEGER PRIMARY KEY, question TEXT, category TEXT, status TEXT DEFAULT 'open');
    """)
    return db

def add_document(name, text):
    parts = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks = [p[i:i + 800] for p in parts for i in range(0, len(p), 800)]
    db = database()
    with db:
        db.execute("DELETE FROM chunks WHERE source=?", (name,))
        db.executemany("INSERT INTO chunks VALUES(?,?)", [(name, c) for c in chunks])
    db.close()
    return len(chunks)

def search(question, rows, threshold=0.2):
    if not rows:
        return None
    v = TfidfVectorizer(stop_words="english")
    scores = cosine_similarity(v.fit_transform([t for _, t in rows]), v.transform([question])).ravel()
    best = scores.argmax()
    return rows[best] if scores[best] >= threshold else None

def phrase(question, passage):
    if not os.getenv("OPENAI_API_KEY"):
        return passage  # offline mode
    from openai import OpenAI
    reply = OpenAI().chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[{"role": "system", "content": "Answer only from the context. Say if it is not there."},
                  {"role": "user", "content": f"Context: {passage}\nQuestion: {question}"}])
    return reply.choices[0].message.content

def ask(question):
    db = database()
    hit = search(question, db.execute("SELECT source, text FROM chunks").fetchall())
    with db:
        if hit:
            result = {"answer": phrase(question, hit[1]), "source": hit[0], "ticket": None}
        else:
            category = classifier.predict([question])[0]
            ticket = db.execute("INSERT INTO tickets(question, category) VALUES(?,?)", (question, category)).lastrowid
            result = {"answer": f"No answer found. Ticket {ticket} created for the {category} team.", "source": None, "ticket": ticket}
        db.execute("INSERT INTO history VALUES(?,?,?)", (question, result["answer"], result["source"]))
    db.close()
    return result
