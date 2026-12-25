from contextlib import asynccontextmanager
from datetime import date
from typing import Literal

import psycopg
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import matching
from .auth import ALLOWED_EMAIL_DOMAIN, check_password, current_user, hash_password, make_token
from .db import connect, create_tables


@asynccontextmanager
async def lifespan(app):
    create_tables()
    yield


app = FastAPI(title="Campus Lost and Found API", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["*"], allow_headers=["*"])

CATEGORIES = ["Phone", "Wallet", "ID card", "Keys", "Bag", "Laptop", "Book", "Clothing", "Other"]
PLACES = ["Library", "Canteen", "Main building", "Sports hall", "Car park", "Other"]


class Register(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str
    password: str = Field(min_length=8)


class Login(BaseModel):
    email: str
    password: str


class NewItem(BaseModel):
    type: Literal["lost", "found"]
    title: str = Field(min_length=1, max_length=120)
    category: str
    description: str = Field(min_length=1)
    place: str
    event_date: date
    check_question: str | None = None
    private_detail: str | None = None


PUBLIC_ITEM = "i.id, i.type, i.title, i.category, i.description, i.place, i.event_date, i.check_question, i.status, i.created_at, u.name AS poster"


@app.get("/api/options")
def options():
    return {"categories": CATEGORIES, "places": PLACES}


@app.post("/api/register", status_code=201)
def register(body: Register):
    email = body.email.strip().lower()
    if ALLOWED_EMAIL_DOMAIN and not email.endswith("@" + ALLOWED_EMAIL_DOMAIN):
        raise HTTPException(400, f"Please use your @{ALLOWED_EMAIL_DOMAIN} email")
    try:
        with connect() as conn:
            user = conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s) RETURNING id",
                (body.name.strip(), email, hash_password(body.password)),
            ).fetchone()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(400, "This email already has an account")
    return {"token": make_token(user["id"])}


@app.post("/api/login")
def login(body: Login):
    with connect() as conn:
        user = conn.execute("SELECT id, password_hash FROM users WHERE email = %s", (body.email.strip().lower(),)).fetchone()
    if user is None or not check_password(body.password, user["password_hash"]):
        raise HTTPException(400, "Wrong email or password")
    return {"token": make_token(user["id"])}


@app.get("/api/me")
def me(user: dict = Depends(current_user)):
    return user


@app.get("/api/items")
def list_items(q: str = "", type: str = "", category: str = ""):
    sql = f"SELECT {PUBLIC_ITEM} FROM items i JOIN users u ON u.id = i.user_id WHERE i.status = 'open'"
    params = []
    if q:
        sql += " AND (i.title ILIKE %s OR i.description ILIKE %s)"
        params += [f"%{q}%", f"%{q}%"]
    if type:
        sql += " AND i.type = %s"
        params.append(type)
    if category:
        sql += " AND i.category = %s"
        params.append(category)
    with connect() as conn:
        return conn.execute(sql + " ORDER BY i.created_at DESC LIMIT 100", params).fetchall()


@app.get("/api/items/{item_id}")
def get_item(item_id: int):
    with connect() as conn:
        item = conn.execute(f"SELECT {PUBLIC_ITEM} FROM items i JOIN users u ON u.id = i.user_id WHERE i.id = %s", (item_id,)).fetchone()
    if item is None:
        raise HTTPException(404, "Item not found")
    return item


@app.post("/api/items", status_code=201)
def post_item(body: NewItem, user: dict = Depends(current_user)):
    if body.category not in CATEGORIES or body.place not in PLACES:
        raise HTTPException(400, "Pick a category and place from the list")
    if body.type == "found" and not (body.check_question and body.private_detail):
        raise HTTPException(400, "Found items need a check question and a private answer")
    with connect() as conn:
        item = conn.execute(
            """INSERT INTO items (user_id, type, title, category, description, place, event_date, check_question, private_detail)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING *""",
            (user["id"], body.type, body.title, body.category, body.description, body.place,
             body.event_date, body.check_question, body.private_detail),
        ).fetchone()
        other = "found" if item["type"] == "lost" else "lost"
        candidates = conn.execute("SELECT * FROM items WHERE type = %s AND status = 'open'", (other,)).fetchall()
        matches = 0
        for c in candidates:
            lost, found = (item, c) if item["type"] == "lost" else (c, item)
            points = matching.score(lost, found)
            if points >= matching.MATCH_THRESHOLD:
                conn.execute(
                    "INSERT INTO matches (lost_item_id, found_item_id, score) VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
                    (lost["id"], found["id"], points),
                )
                matches += 1
    return {"id": item["id"], "matches": matches}
