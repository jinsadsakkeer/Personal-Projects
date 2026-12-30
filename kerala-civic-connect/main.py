"""Kerala Civic Connect: report and track local problems."""
import os, secrets
from pathlib import Path
from typing import Literal
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
import classifier, db, duplicates

DISTRICTS = ["Thiruvananthapuram", "Kollam", "Pathanamthitta", "Alappuzha", "Kottayam", "Idukki", "Ernakulam",
             "Thrissur", "Palakkad", "Malappuram", "Kozhikode", "Wayanad", "Kannur", "Kasaragod"]
app = FastAPI(title="Kerala Civic Connect")

class NewComplaint(BaseModel):
    district: str
    place: str = Field(min_length=2, max_length=100)
    text: str = Field(min_length=5, max_length=1000)

class Update(BaseModel):
    status: Literal["open", "in_progress", "resolved", "rejected"]
    note: str = Field(default="", max_length=500)

def officer(x_officer_key: str = Header(default="")):
    key = os.getenv("OFFICER_KEY", "")
    if not key or not secrets.compare_digest(x_officer_key.encode(), key.encode()):
        raise HTTPException(401, "Officer key required")

def query(sql, args=()):
    con = db.connect()
    rows = [dict(r) for r in con.execute(sql, args)]
    con.close()
    return rows

@app.get("/", response_class=HTMLResponse)
def home():
    page = Path(__file__).with_name("index.html").read_text(encoding="utf-8")
    return page.replace("<!--districts-->", "".join(f"<option>{d}</option>" for d in DISTRICTS))

@app.post("/complaints", status_code=201)
def create(c: NewComplaint):
    if c.district not in DISTRICTS:
        raise HTTPException(422, "Unknown district")
    department, confidence = classifier.classify(c.text)
    open_rows = query("SELECT id, text FROM complaints WHERE district=? AND status!='resolved'", (c.district,))
    duplicate = duplicates.find(c.text, open_rows)
    con = db.connect()
    with con:
        cid = con.execute("INSERT INTO complaints(district,place,text,department,duplicate_of) VALUES(?,?,?,?,?)",
                          (c.district, c.place, c.text, str(department), duplicate)).lastrowid
    con.close()
    return {"id": cid, "department": str(department), "confidence": confidence, "possible_duplicate_of": duplicate}

@app.get("/complaints/{cid}")
def track(cid: int):
    rows = query("SELECT * FROM complaints WHERE id=?", (cid,))
    if not rows:
        raise HTTPException(404, "Not found")
    history = query("SELECT status, note, created FROM updates WHERE complaint_id=?", (cid,))
    return {**rows[0], "history": history}

@app.get("/complaints", dependencies=[Depends(officer)])
def listing(district: str = "", status: str = ""):
    return query("SELECT * FROM complaints WHERE (?='' OR district=?) AND (?='' OR status=?) ORDER BY id DESC",
                 (district, district, status, status))

@app.patch("/complaints/{cid}", dependencies=[Depends(officer)])
def change(cid: int, u: Update):
    track(cid)
    con = db.connect()
    with con:
        con.execute("UPDATE complaints SET status=? WHERE id=?", (u.status, cid))
        con.execute("INSERT INTO updates(complaint_id,status,note) VALUES(?,?,?)", (cid, u.status, u.note))
    con.close()
    return track(cid)

@app.get("/stats")
def stats():
    return {k: query(f"SELECT {k}, COUNT(*) AS total FROM complaints GROUP BY {k}")
            for k in ("district", "department", "status")}
