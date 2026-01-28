from sanic import Blueprint, json
from sanic.request import Request
from sqlalchemy import select
from app.database import get_db
from app.auth import verify_password
from app.models import User, Account, Payment

user_bp = Blueprint("user", url_prefix="/user")


@user_bp.post("/login")
async def login(request: Request):
    data = request.json
    email = data.get("email")
    password = data.get("password")

    async for db in get_db():
        user = (await db.execute(select(User).where(User.email == email))).scalar_one_or_none()
        if user and verify_password(password, user.password_hash):
            return json({
                "id": user.id,
                "email": user.email,
                "full_name": user.full_name,
                "is_admin": bool(user.is_admin)
            })
        return json({"error": "Invalid credentials"}, status=401)


@user_bp.get("/me")
async def me(request: Request):
    user_id = request.ctx.user_id  # предполагается middleware (упрощённо — можно передавать в заголовке)
    async for db in get_db():
        user = (await db.execute(select(User).where(User.id == user_id))).scalar_one_or_none()
        if not user:
            return json({"error": "Not found"}, status=404)
        return json({
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name
        })


@user_bp.get("/accounts")
async def get_accounts(request: Request):
    user_id = request.ctx.user_id
    async for db in get_db():
        accounts = (await db.execute(select(Account).where(Account.user_id == user_id))).scalars().all()
        return json([{"id": a.id, "balance": a.balance} for a in accounts])


@user_bp.get("/payments")
async def get_payments(request: Request):
    user_id = request.ctx.user_id
    async for db in get_db():
        payments = (await db.execute(select(Payment).where(Payment.user_id == user_id))).scalars().all()
        return json([{
            "transaction_id": p.transaction_id,
            "account_id": p.account_id,
            "amount": p.amount
        } for p in payments])

# Примечание: Для упрощения можно передавать user_id в заголовке X-User-ID (в продакшене — JWT).