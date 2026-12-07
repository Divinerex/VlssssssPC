# -*- coding: utf-8 -*-
"""VlssssssPc — серверная часть (ПР 3). FastAPI + SQLite.

Запуск: uvicorn app.main:app --reload --port 8000
"""
import json
import os
import re
import sqlite3
import uuid
from datetime import datetime, timezone

import bcrypt
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC_DIR = os.path.join(BASE_DIR, "app", "static")
DATA_FILE = os.path.join(BASE_DIR, "components.json")
DB_PATH = os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "forgepc.db"))

app = FastAPI(title="VlssssssPc API", docs_url="/api/docs", openapi_url="/api/openapi.json")


# ---------------------------------------------------------------- База данных

def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    conn = get_db()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT NOT NULL UNIQUE,
            email         TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at    TEXT NOT NULL DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS components (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            category    TEXT NOT NULL,
            brand       TEXT NOT NULL,
            price       INTEGER NOT NULL CHECK (price >= 0),
            image       TEXT NOT NULL,
            short       TEXT NOT NULL,
            description TEXT NOT NULL,
            specs       TEXT NOT NULL,  -- JSON-объект с характеристиками
            meta        TEXT NOT NULL DEFAULT '{}',  -- JSON для проверок совместимости
            gallery     TEXT NOT NULL DEFAULT '[]'   -- JSON-массив дополнительных фото
        );
        CREATE TABLE IF NOT EXISTS builds (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            total_price INTEGER NOT NULL,
            created_at  TEXT NOT NULL DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS build_items (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            build_id     INTEGER NOT NULL REFERENCES builds(id) ON DELETE CASCADE,
            component_id INTEGER NOT NULL REFERENCES components(id)
        );
        CREATE TABLE IF NOT EXISTS sessions (
            token      TEXT PRIMARY KEY,
            user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        );
        """
    )
    count = conn.execute("SELECT COUNT(*) AS n FROM components").fetchone()["n"]
    if count == 0:
        with open(DATA_FILE, encoding="utf-8") as f:
            components = json.load(f)
        for c in components:
            conn.execute(
                # параметризованный запрос: значения передаются отдельно от текста SQL
                "INSERT INTO components (id, name, category, brand, price, image, short, description, specs, meta, gallery)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    c["id"], c["name"], c["category"], c["brand"], c["price"],
                    c["image"], c["short"], c["description"],
                    json.dumps(c["specs"], ensure_ascii=False),
                    json.dumps(c.get("meta", {}), ensure_ascii=False),
                    json.dumps(c.get("gallery", []), ensure_ascii=False),
                ),
            )
    # тестовая учётная запись для проверки (пароль — только хеш)
    demo = conn.execute("SELECT id FROM users WHERE username = ?", ("demo",)).fetchone()
    if demo is None:
        conn.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            ("demo", "demo@forgepc.example", hash_password("demo1234")),
        )
    conn.commit()
    conn.close()


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def check_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def row_to_component(row: sqlite3.Row) -> dict:
    c = dict(row)
    c["specs"] = json.loads(c["specs"])
    c["meta"] = json.loads(c.get("meta") or "{}")
    c["gallery"] = json.loads(c.get("gallery") or "[]")
    return c


# ------------------------------------------------------------------- Модели

USERNAME_RE = re.compile(r"^[A-Za-z0-9_-]{3,32}$")
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$")


class RegisterIn(BaseModel):
    username: str = Field(min_length=3, max_length=32)
    email: str = Field(min_length=5, max_length=120)
    password: str = Field(min_length=6, max_length=128)

    @field_validator("username")
    @classmethod
    def _username_ok(cls, v: str) -> str:
        v = v.strip()
        if not USERNAME_RE.match(v):
            raise ValueError("Имя пользователя: 3–32 символа (латиница, цифры, дефис, подчёркивание)")
        return v

    @field_validator("email")
    @classmethod
    def _email_ok(cls, v: str) -> str:
        v = v.strip().lower()
        if not EMAIL_RE.match(v):
            raise ValueError("Некорректный адрес электронной почты")
        return v

    @field_validator("password")
    @classmethod
    def _password_ok(cls, v: str) -> str:
        if not re.search(r"[A-Za-zА-Яа-я]", v):
            raise ValueError("Пароль должен содержать хотя бы одну букву")
        return v


class LoginIn(BaseModel):
    username: str
    password: str


class BuildIn(BaseModel):
    items: list[int] = Field(min_length=1, max_length=64)


# ------------------------------------------------------------------- Аутентификация

def get_current_user(request: Request) -> sqlite3.Row:
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(401, "Требуется авторизация: заголовок Authorization: Bearer <token>")
    token = auth.removeprefix("Bearer ").strip()
    conn = get_db()
    row = conn.execute(
        "SELECT u.* FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token = ?",
        (token,),
    ).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(401, "Недействительный или просроченный токен")
    return row


# ---------------------------------------------------------------------- API

@app.get("/api/health")
def health():
    return {"status": "ok", "time": datetime.now(timezone.utc).isoformat()}


@app.get("/api/components")
def list_components(category: str = "", brand: str = "", max_price: int = 0, sort: str = "popular"):
    query = "SELECT * FROM components WHERE 1 = 1"
    params: list = []
    if category:
        query += " AND category = ?"
        params.append(category)
    if brand:
        query += " AND brand = ?"
        params.append(brand)
    if max_price > 0:
        query += " AND price <= ?"
        params.append(max_price)
    order_by = {
        "popular": "id ASC",
        "price-asc": "price ASC",
        "price-desc": "price DESC",
        "name": "name COLLATE NOCASE ASC",
    }.get(sort, "id ASC")
    query += f" ORDER BY {order_by}"
    conn = get_db()
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [row_to_component(r) for r in rows]


@app.get("/api/components/{component_id}")
def get_component(component_id: int):
    conn = get_db()
    row = conn.execute("SELECT * FROM components WHERE id = ?", (component_id,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(404, "Комплектующее с таким id не найдено")
    return row_to_component(row)


@app.post("/api/register", status_code=201)
def register(data: RegisterIn):
    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (data.username.strip(), data.email.strip().lower(), hash_password(data.password)),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(409, "Пользователь с таким именем или e-mail уже существует")
    user_id = conn.execute(
        "SELECT id FROM users WHERE username = ?", (data.username.strip(),)
    ).fetchone()["id"]
    token = uuid.uuid4().hex
    conn.execute("INSERT INTO sessions (token, user_id) VALUES (?, ?)", (token, user_id))
    conn.commit()
    conn.close()
    return {"token": token, "username": data.username.strip()}


@app.post("/api/login")
def login(data: LoginIn):
    ident = data.username.strip()
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM users WHERE username = ? OR email = ?", (ident, ident.lower())
    ).fetchone()
    if row is None or not check_password(data.password, row["password_hash"]):
        conn.close()
        raise HTTPException(401, "Неверный логин или пароль")
    token = uuid.uuid4().hex
    conn.execute("INSERT INTO sessions (token, user_id) VALUES (?, ?)", (token, row["id"]))
    conn.commit()
    conn.close()
    return {"token": token, "username": row["username"]}


@app.get("/api/me")
def me(user: sqlite3.Row = Depends(get_current_user)):
    return {"id": user["id"], "username": user["username"], "email": user["email"],
            "registered_at": user["created_at"]}


@app.post("/api/builds", status_code=201)
def create_build(data: BuildIn, user: sqlite3.Row = Depends(get_current_user)):
    conn = get_db()
    placeholders = ",".join("?" for _ in data.items)
    rows = conn.execute(
        f"SELECT id, price FROM components WHERE id IN ({placeholders})", tuple(data.items)
    ).fetchall()
    found = {r["id"]: r["price"] for r in rows}
    missing = [i for i in data.items if i not in found]
    if missing:
        conn.close()
        raise HTTPException(404, f"Неизвестные id комплектующих: {missing}")
    total = sum(found[i] for i in data.items)
    try:
        cur = conn.execute(
            "INSERT INTO builds (user_id, total_price) VALUES (?, ?)", (user["id"], total)
        )
        build_id = cur.lastrowid
        conn.executemany(
            "INSERT INTO build_items (build_id, component_id) VALUES (?, ?)",
            [(build_id, i) for i in data.items],
        )
        conn.commit()
    except sqlite3.Error:
        conn.rollback()
        conn.close()
        raise HTTPException(500, "Не удалось сохранить сборку")
    conn.close()
    return {"id": build_id, "total_price": total}


@app.get("/api/builds")
def list_builds(user: sqlite3.Row = Depends(get_current_user)):
    conn = get_db()
    builds = conn.execute(
        "SELECT * FROM builds WHERE user_id = ? ORDER BY id DESC", (user["id"],)
    ).fetchall()
    result = []
    for b in builds:
        items = conn.execute(
            "SELECT c.* FROM build_items bi JOIN components c ON c.id = bi.component_id"
            " WHERE bi.build_id = ? ORDER BY bi.id",
            (b["id"],),
        ).fetchall()
        result.append({
            "id": b["id"],
            "total_price": b["total_price"],
            "created_at": b["created_at"],
            "items": [row_to_component(r) for r in items],
        })
    conn.close()
    return result


# -------------------------------------------------------------- Статический фронтенд

@app.on_event("startup")
def startup():
    init_db()


app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
