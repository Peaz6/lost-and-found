# Campus Lost and Found

Group project at Krirk University (Bangkok). A website where students, lecturers and staff post lost and found items. The system matches lost posts with found posts and alerts the owner. Library staff (admins) check claims and hand items over at the library counter.

Group: Peace Hkaung Lwan, Min Hein Thu, Nyan Linn Maung, Thaw Zin Oo@Innocent. Peace builds the code.

## Stack
- frontend/: React + Vite. Dev server proxies /api to 127.0.0.1:8000.
- backend/: Python FastAPI, psycopg with plain SQL, JWT login tokens, bcrypt passwords.
- Database: PostgreSQL 17 (docker compose, 127.0.0.1:5433, db/user/password all `lostfound`). Tables in backend/app/schema.sql, created on startup.
- Tests: pytest in backend/tests.

## Rules of the app
- Sign up only with an @krirk.ac.th email.
- Found posts need a check question plus a private answer that only admins see.
- Matching score (backend/app/matching.py): same category +40, same place +30, found from 1 day before to 7 days after the loss +20, shared keywords +5 each (max +20). 60 or more saves a match and alerts the owner (email, or LINE if linked). Runs both ways on every new post.
- Claim flow: owner answers the check question, claim is Pending, admin approves or rejects, owner collects at the library counter, handover recorded, item marked Returned. ID cards: staff compare the photo with the person.

## Status
Built: register, login, post items, search, matching on post.
Not built yet: claims, admin pages, email and LINE alerts, photo upload, user's own posts page.

## How to work
- Commit straight to main. Never make branches. Push one commit at a time.
- No Claude co-author lines in commits.
- Never commit .env.
- Replies: short, simple English, no em dashes.
- No AI features in the app.
