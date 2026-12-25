# Campus Lost and Found

A website for Krirk University where students and staff post lost and found items.
The system matches lost posts with found posts and alerts the owner.

Built with React (Vite), Python (FastAPI) and PostgreSQL.

## Run it

1. Start the database: `docker compose up -d`
2. Backend: `cd backend && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/uvicorn app.main:app --reload`
3. Frontend: `cd frontend && npm install && npm run dev`, then open http://localhost:5173

API docs: http://127.0.0.1:8000/docs. Tests: `cd backend && .venv/bin/python -m pytest`

## Group members

Peace Hkaung Lwan, Min Hein Thu, Nyan Linn Maung, Thaw Zin Oo@Innocent
