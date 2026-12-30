import os, sys, tempfile
os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "t.db")
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
SHIP = {"vessel": "Sample Star", "length": 350, "eta": "2027-01-05T08:00", "etd": "2027-01-05T18:00"}

def test_berth_and_clash():
    assert client.post("/visits", json=SHIP).json()["berth"] == "B3"
    assert client.post("/visits", json=SHIP).status_code == 409
    assert client.post("/visits", json={**SHIP, "length": 150}).json()["berth"] == "B1"

def test_container_steps():
    vid = client.post("/visits", json={**SHIP, "length": 250}).json()["id"]
    assert client.post("/containers", json={"number": "ABCD1234567", "visit_id": vid}).status_code == 201
    assert client.patch("/containers/ABCD1234567", json={"status": "departed"}).status_code == 409
    assert client.patch("/containers/ABCD1234567", json={"status": "in_yard"}).status_code == 200

def test_bad_times():
    assert client.post("/visits", json={**SHIP, "etd": SHIP["eta"]}).status_code == 422
