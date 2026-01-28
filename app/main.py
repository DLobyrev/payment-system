import asyncio
from sanic import Sanic
from sanic.response import json
from sqlalchemy import select
from app.database import engine, AsyncSessionLocal
from app.models import Base, User, Account
from app.auth import hash_password
from app.config import (
    DEFAULT_ADMIN_EMAIL, DEFAULT_ADMIN_PASSWORD,
    DEFAULT_USER_EMAIL, DEFAULT_USER_PASSWORD, DEFAULT_USER_NAME
)
from app.routes import api_v1

app = Sanic("PaymentSystem")
app.blueprint(api_v1)


@app.before_server_start
async def setup_db(app, loop):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        # Админ
        admin = (await session.execute(select(User).where(User.email == DEFAULT_ADMIN_EMAIL))).scalar_one_or_none()
        if not admin:
            admin = User(
                email=DEFAULT_ADMIN_EMAIL,
                full_name="Admin User",
                password_hash=hash_password(DEFAULT_ADMIN_PASSWORD),
                is_admin=1
            )
            session.add(admin)
            await session.commit()
            await session.refresh(admin)

        # Пользователь
        user = (await session.execute(select(User).where(User.email == DEFAULT_USER_EMAIL))).scalar_one_or_none()
        if not user:
            user = User(
                email=DEFAULT_USER_EMAIL,
                full_name=DEFAULT_USER_NAME,
                password_hash=hash_password(DEFAULT_USER_PASSWORD),
                is_admin=0
            )
            session.add(user)
            await session.commit()
            await session.refresh(user)

            # Счёт
            account = Account(user_id=user.id, balance=0.0)
            session.add(account)
            await session.commit()


@app.get("/")
async def root(request):
    return json({"message": "Payment System API"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True, auto_reload=True)