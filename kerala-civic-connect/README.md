# Kerala Civic Connect
Demo project for reporting and tracking local problems across Kerala's 14 districts. Not an official government service.

## Features
- Complaints in Malayalam or English, routed to electricity, water, roads or waste
- Possible-duplicate detection
- Status tracking with history; officer actions protected by a key
- Statistics by district, department and status

## Run
    pip install -r requirements.txt
    OFFICER_KEY=choose-a-key uvicorn main:app --reload
On Windows PowerShell set `$env:OFFICER_KEY="choose-a-key"` first. API docs: /docs. Tests: `pytest`

## Limits and next steps
Small made-up training data and a shared officer key. Next: user accounts, photos, district map.
