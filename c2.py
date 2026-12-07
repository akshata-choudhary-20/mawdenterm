#a
import sqlite3
from typing import Literal
from fastapi import FastAPI
from pydantic import BaseModel, Field
import hashlib

db_path = "shop.db"
app = FastAPI()


def get_db() : 
 conn = sqlite3.connect(db_path)
 conn.row_factory = sqlite3.Row
 return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin', 'student'))
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            price REAL NOT NULL CHECK(price > 0)
        )
        """
    )

    existing_admin = cur.execute(
        "SELECT id FROM users WHERE username = ?", ("admin",)
    ).fetchone()
    if not existing_admin:
        admin_hash = hash_password("admin123") 
        cur.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            ("admin", admin_hash, "admin"),
        )

    conn.commit()
    conn.close()


    init_db()

class UserRegister(BaseModel):
    username: str 
    password: str 

class UserOut(BaseModel):
    id: int
    username: str
    role: Literal["admin", "student"]

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class BookCreate(BaseModel):
    title: str 
    author: str 
    price: float 


class BookUpdate(BaseModel):
    title: str 
    author: str 
    price: float 


class BookOut(BaseModel):
    id: int
    title: str
    author: str
    price: float

#c
from fastapi import HTTPException, status


@app.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(payload: UserRegister) :
    conn = get_db()
    cur = conn.cursor()

    existing = cur.execute(
        "SELECT id FROM users WHERE username = ?", (payload.username,)
    ).fetchone()
    if existing:
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists",
        )

    hashed_pw = hash_password(payload.password)
    cur.execute(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
        (payload.username, hashed_pw, "student"),
    )
    conn.commit()
    user_id = cur.lastrowid
    conn.close()

    return {"id": user_id, "username": payload.username, "role": "student"}

#d
import base64
import json
import time
from fastapi import FastAPI, Depends
import hmac
import hashlib
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

JWT_SECRET = "change-this-secret-key-in-production"
JWT_EXPIRE_SECONDS = 30 * 60  
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")


def _b64url_encode(data: bytes):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) :
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode((data + padding).encode("ascii"))


def create_access_token(username: str, role: str) :
    header = _b64url_encode(json.dumps({"alg": "HS256", "typ": "JWT"}).encode("utf-8"))
    payload = {
        "sub": username,
        "role": role,
        "exp": int(time.time()) + JWT_EXPIRE_SECONDS,
    }
    body = _b64url_encode(json.dumps(payload).encode("utf-8"))
    signing_input = f"{header}.{body}".encode("ascii")
    signature = hmac.new(JWT_SECRET.encode("utf-8"), signing_input, hashlib.sha256).digest()
    return f"{header}.{body}.{_b64url_encode(signature)}"


def decode_access_token(token: str) -> dict:
    try:
        header_b64, body_b64, sig_b64 = token.split(".")
        signing_input = f"{header_b64}.{body_b64}".encode("ascii")
        expected_sig = hmac.new(JWT_SECRET.encode("utf-8"), signing_input, hashlib.sha256).digest()
        actual_sig = _b64url_decode(sig_b64)
        if not hmac.compare_digest(expected_sig, actual_sig):
            raise ValueError("Invalid signature")

        payload = json.loads(_b64url_decode(body_b64).decode("utf-8"))
        if "sub" not in payload or "role" not in payload or "exp" not in payload:
            raise ValueError("Missing claims")
        if int(time.time()) >= int(payload["exp"]):
            raise ValueError("Token expired")
        return payload
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )


@app.post("/login", response_model=TokenResponse)
def login(form_data: OAuth2PasswordRequestForm = Depends()) -> TokenResponse:
    conn = get_db()
    user = conn.execute(
        "SELECT username, password, role FROM users WHERE username = ?",
        (form_data.username,),
    ).fetchone()
    conn.close()

    if not user or not verify_password(form_data.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(username=user["username"], role=user["role"])
    return TokenResponse(access_token=token)

#e
def get_current_user(token: str = Depends(oauth2_scheme)) :
    return decode_access_token(token)


@app.get("/books", response_model=list[BookOut])
def list_books(current_user: dict = Depends(get_current_user)) :
    conn = get_db()
    rows = conn.execute("SELECT id, title, author, price FROM books ORDER BY id").fetchall()
    conn.close()
    return [BookOut(**dict(row)) for row in rows]

#f 
def require_admin(current_user: dict = Depends(get_current_user)) :
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required",
        )
    return current_user


@app.post("/books", response_model=BookOut, status_code=status.HTTP_201_CREATED)
def create_book(
    book: BookCreate,
    _: dict = Depends(require_admin),
) :
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO books (title, author, price) VALUES (?, ?, ?)",
        (book.title, book.author, book.price),
    )
    conn.commit()
    book_id = cur.lastrowid
    conn.close()
    return BookOut(id=book_id, title=book.title, author=book.author, price=book.price)


@app.put("/books/{book_id}", )
def update_book(
    book_id: int,
    book: BookUpdate,
    _: dict = Depends(require_admin),
) :
    conn = get_db()
    cur = conn.cursor()
    existing = cur.execute("SELECT id FROM books WHERE id = ?", (book_id,)).fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    cur.execute(
        "UPDATE books SET title = ?, author = ?, price = ? WHERE id = ?",
        (book.title, book.author, book.price, book_id),
    )
    conn.commit()
    conn.close()
    return BookOut(id=book_id, title=book.title, author=book.author, price=book.price)


@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(
    book_id: int,
    _: dict = Depends(require_admin),
) :
    conn = get_db()
    cur = conn.cursor()
    existing = cur.execute("SELECT id FROM books WHERE id = ?", (book_id,)).fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    cur.execute("DELETE FROM books WHERE id = ?", (book_id,))
    conn.commit()
    conn.close()    