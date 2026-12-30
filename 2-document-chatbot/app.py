"""Answer questions from a document: retrieve passages, then let an LLM phrase the answer."""
import os, sys
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def retrieve(question, text, k=2):
    chunks = [c.strip() for c in text.split("\n\n") if c.strip()]
    v = TfidfVectorizer(stop_words="english")
    m = v.fit_transform(chunks)
    s = cosine_similarity(v.transform([question]), m)[0]
    return [chunks[i] for i in s.argsort()[::-1][:k] if s[i] > 0]

def answer(question, text):
    found = retrieve(question, text)
    if not found:
        return "I could not find that in the document."
    if not os.getenv("OPENAI_API_KEY"):
        return found[0]  # offline mode: show the best passage
    from openai import OpenAI
    prompt = "Answer only from this context:\n" + "\n\n".join(found) + "\nQuestion: " + question
    r = OpenAI().chat.completions.create(model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                                         messages=[{"role": "user", "content": prompt}])
    return r.choices[0].message.content

if __name__ == "__main__":
    print(answer(" ".join(sys.argv[1:]) or "How do I reset my password?", Path(__file__).with_name("handbook.txt").read_text()))
