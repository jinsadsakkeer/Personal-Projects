"""Small PyTorch sentiment model served as a REST API."""
import re, torch
from torch import nn
from fastapi import FastAPI
from pydantic import BaseModel

torch.manual_seed(0)
POS = ["great service", "very helpful team", "fast and good", "i love this product", "excellent support", "happy with it"]
NEG = ["bad service", "very slow response", "i hate this product", "terrible support", "not happy", "poor quality"]
words = lambda t: re.findall(r"[a-z]+", t.lower())
VOCAB = {w: i for i, w in enumerate(sorted({w for t in POS + NEG for w in words(t)}))}

def vector(text):
    v = torch.zeros(len(VOCAB))
    for w in words(text):
        if w in VOCAB: v[VOCAB[w]] += 1
    return v

model = nn.Linear(len(VOCAB), 1)
X = torch.stack([vector(t) for t in POS + NEG])
y = torch.tensor([1.0] * len(POS) + [0.0] * len(NEG)).unsqueeze(1)
opt = torch.optim.Adam(model.parameters(), lr=0.1)
for _ in range(200):
    opt.zero_grad(); nn.functional.binary_cross_entropy_with_logits(model(X), y).backward(); opt.step()

def predict(text):
    if not vector(text).any(): return {"label": "unknown", "score": 0.5}
    with torch.no_grad(): p = torch.sigmoid(model(vector(text))).item()
    return {"label": "positive" if p >= 0.5 else "negative", "score": round(p, 3)}

api = FastAPI(title="Sentiment API")
class Review(BaseModel): text: str
@api.post("/predict")
def endpoint(review: Review): return predict(review.text)
