import os, sys, tempfile
os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "t.db")
os.environ.pop("OPENAI_API_KEY", None)
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from fastapi.testclient import TestClient
from app import app
client = TestClient(app)
GUIDE = b"Password reset: open the portal and choose Forgot Password.\n\nPrinter: restart the printer and check the cable."

def test_upload_and_answer():
    assert client.post("/documents", files={"file": ("guide.txt", GUIDE)}).json()["chunks"] == 2
    r = client.post("/ask", json={"text": "how to reset password"}).json()
    assert r["source"] == "guide.txt" and "Forgot Password" in r["answer"]

def test_unknown_question_creates_ticket():
    r = client.post("/ask", json={"text": "vpn disconnects"}).json()
    assert r["ticket"] and client.get("/tickets").json()[-1]["category"] == "network"

def test_bad_input():
    assert client.post("/documents", files={"file": ("a.exe", b"x")}).status_code == 400
    assert client.post("/ask", json={"text": ""}).status_code == 422
