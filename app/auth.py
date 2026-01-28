import hashlib
from sanic import Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import User


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(plain: str, hashed: str) -> bool:
    return hash_password(plain) == hashed


def verify_signature(data: dict, secret_key: str) -> bool:
    keys_sorted = sorted([k for k in data.keys() if k != "signature"])
    values = "".join(str(data[k]) for k in keys_sorted) + secret_key
    expected = hashlib.sha256(values.encode()).hexdigest()
    return data.get("signature") == expected
