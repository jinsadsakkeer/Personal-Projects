"""Turn plain-text invoices into a CSV and a SQLite table."""
import csv, re, sqlite3, sys
from pathlib import Path

PATTERNS = {"number": r"Invoice\s*(?:No|#)\s*[:.]?\s*(\S+)", "date": r"Date\s*:\s*([\d/-]+)",
            "total": r"^Total\s*:\s*(?:AED)?\s*([\d,]+(?:\.\d+)?)"}

def extract(text):
    row = {}
    for key, pattern in PATTERNS.items():
        m = re.search(pattern, text, re.I | re.M)
        row[key] = m.group(1) if m else None
    if row["total"]:
        row["total"] = float(row["total"].replace(",", ""))
    return row

def run(folder, out="."):
    rows = [extract(p.read_text()) for p in sorted(Path(folder).glob("*.txt"))]
    with open(Path(out, "invoices.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, PATTERNS); w.writeheader(); w.writerows(rows)
    db = sqlite3.connect(Path(out, "invoices.db"))
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS invoices(number TEXT PRIMARY KEY, date TEXT, total REAL)")
        db.executemany("INSERT OR REPLACE INTO invoices VALUES(:number,:date,:total)", [r for r in rows if r["number"]])
    db.close()
    return rows

if __name__ == "__main__":
    here = Path(__file__).parent
    print(run(sys.argv[1] if len(sys.argv) > 1 else here / "samples", here))
