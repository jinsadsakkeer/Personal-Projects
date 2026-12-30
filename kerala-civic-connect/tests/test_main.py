import os, sys, tempfile
os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "t.db")
os.environ["OFFICER_KEY"] = "test-key"
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
KEY = {"X-Officer-Key": "test-key"}
BODY = {"district": "Thrissur", "place": "Town", "text": "ഞങ്ങളുടെ വീട്ടിൽ വെള്ളം വരുന്നില്ല"}

def test_routing_and_duplicate():
    first = client.post("/complaints", json=BODY).json()
    second = client.post("/complaints", json=BODY).json()
    assert first["department"] == "water" and second["possible_duplicate_of"] == first["id"]

def test_officer_updates_status():
    cid = client.post("/complaints", json=BODY).json()["id"]
    assert client.patch(f"/complaints/{cid}", json={"status": "resolved"}).status_code == 401
    done = client.patch(f"/complaints/{cid}", json={"status": "resolved", "note": "Fixed"}, headers=KEY).json()
    assert done["status"] == "resolved" and done["history"][0]["note"] == "Fixed"

def test_validation_and_pages():
    assert client.post("/complaints", json={**BODY, "district": "Dubai"}).status_code == 422
    assert client.get("/complaints/999").status_code == 404
    assert "Ernakulam" in client.get("/").text and client.get("/stats").status_code == 200
