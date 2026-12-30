"""REST API and web page."""
import io
from pathlib import Path
from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from pypdf import PdfReader
import core

app = FastAPI(title="IT Helpdesk Assistant")

class Question(BaseModel):
    text: str = Field(min_length=3, max_length=500)

@app.get("/", response_class=HTMLResponse)
def home():
    return Path(__file__).with_name("index.html").read_text()

@app.post("/documents")
def upload(file: UploadFile):
    data = file.file.read()
    if file.filename.lower().endswith(".pdf"):
        text = "\n\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages)
    elif file.filename.lower().endswith(".txt"):
        text = data.decode("utf-8", errors="ignore")
    else:
        raise HTTPException(400, "Upload a PDF or TXT file")
    return {"file": file.filename, "chunks": core.add_document(file.filename, text)}

@app.post("/ask")
def ask(q: Question):
    return core.ask(q.text)

@app.get("/tickets")
def tickets():
    db = core.database()
    rows = db.execute("SELECT id, question, category, status FROM tickets").fetchall()
    db.close()
    return [dict(zip(("id", "question", "category", "status"), r)) for r in rows]
