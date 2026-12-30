# Port Operations Manager
Demo project for a sea port: books ships into berths and tracks containers. Berth sizes and data are made up.

## Features
- Picks the smallest free berth that fits the ship and blocks overlapping bookings
- Container flow: arrived, in yard, customs cleared, departed (no skipping steps)
- REST API, web page and dashboard counts

## Run
    pip install -r requirements.txt
    uvicorn main:app --reload
Open http://127.0.0.1:8000 (API docs at /docs). Tests: `pytest`

## Limits and next steps
No login, so run it locally only. Container numbers are checked for format only.
