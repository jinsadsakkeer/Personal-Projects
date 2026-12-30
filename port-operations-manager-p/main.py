"""Port Operations Manager: berth scheduling and container tracking."""
import os, sqlite3
from datetime import datetime
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field, model_validator

BERTHS = {"B1": 200, "B2": 300, "B3": 400}  # berth: longest ship in metres
STEPS = ["arrived", "in_yard", "customs_cleared", "departed"]
app = FastAPI(title="Port Operations Manager")

def connect():
    db = sqlite3.connect(os.getenv("DB_PATH", "port.db"), timeout=10, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.executescript("""
    CREATE TABLE IF NOT EXISTS visits(id INTEGER PRIMARY KEY, vessel TEXT, length REAL, berth TEXT, eta TEXT, etd TEXT);
    CREATE TABLE IF NOT EXISTS containers(number TEXT PRIMARY KEY, visit_id INTEGER, status TEXT);
    """)
    return db

class Visit(BaseModel):
    vessel: str = Field(min_length=2, max_length=80)
    length: float = Field(gt=0)
    eta: datetime
    etd: datetime

    @model_validator(mode="after")
    def times(self):
        if self.eta.tzinfo or self.etd.tzinfo:
            raise ValueError("Use local port time without a time zone")
        if self.etd <= self.eta:
            raise ValueError("Departure must be after arrival")
        return self

class Container(BaseModel):
    number: str = Field(pattern=r"^[A-Z]{4}\d{7}$")
    visit_id: int

class Status(BaseModel):
    status: Literal["in_yard", "customs_cleared", "departed"]

def rows(sql, args=()):
    db = connect()
    result = [dict(r) for r in db.execute(sql, args)]
    db.close()
    return result

@app.post("/visits", status_code=201)
def schedule(v: Visit):
    eta, etd = v.eta.isoformat(timespec="minutes"), v.etd.isoformat(timespec="minutes")
    db = connect()
    try:
        db.execute("BEGIN IMMEDIATE")  # stops two requests taking the same berth
        for berth, limit in sorted(BERTHS.items(), key=lambda b: b[1]):  # smallest berth that fits
            busy = db.execute("SELECT 1 FROM visits WHERE berth=? AND eta<? AND etd>?", (berth, etd, eta)).fetchone()
            if v.length <= limit and not busy:
                vid = db.execute("INSERT INTO visits(vessel,length,berth,eta,etd) VALUES(?,?,?,?,?)",
                                 (v.vessel, v.length, berth, eta, etd)).lastrowid
                db.execute("COMMIT")
                return {"id": vid, "vessel": v.vessel, "berth": berth}
        raise HTTPException(409, "No suitable berth is free for that time")
    finally:
        db.close()

@app.get("/visits")
def visits():
    return rows("SELECT * FROM visits ORDER BY eta")

@app.post("/containers", status_code=201)
def add_container(c: Container):
    if not rows("SELECT 1 FROM visits WHERE id=?", (c.visit_id,)):
        raise HTTPException(404, "Visit not found")
    db = connect()
    try:
        db.execute("INSERT INTO containers VALUES(?,?,'arrived')", (c.number, c.visit_id))
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Container already registered")
    finally:
        db.close()
    return {"number": c.number, "status": "arrived"}

@app.patch("/containers/{number}")
def move(number: str, s: Status):
    found = rows("SELECT status FROM containers WHERE number=?", (number,))
    if not found:
        raise HTTPException(404, "Container not found")
    if STEPS.index(s.status) != STEPS.index(found[0]["status"]) + 1:
        raise HTTPException(409, f"Cannot move from {found[0]['status']} to {s.status}")
    db = connect()
    db.execute("UPDATE containers SET status=? WHERE number=?", (s.status, number))
    db.close()
    return {"number": number, "status": s.status}

@app.get("/dashboard")
def dashboard():
    return {"visits": rows("SELECT berth, COUNT(*) AS total FROM visits GROUP BY berth"),
            "containers": rows("SELECT status, COUNT(*) AS total FROM containers GROUP BY status")}

@app.get("/", response_class=HTMLResponse)
def home():
    return Path(__file__).with_name("index.html").read_text()
