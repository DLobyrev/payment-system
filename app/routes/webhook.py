from sanic import Blueprint, json
from sanic.request import Request
from sqlalchemy import select
from app.database import get_db
from app.models import User, Account, Payment
from app.auth import verify_signature
from app.config import SECRET_KEY

webhook_bp = Blueprint("webhook", url_prefix="/webhook")

@webhook_bp.post("/payment")
async def handle_payment_webhook(request: Request):
    data = request.json
    if not verify_signature(data, SECRET_KEY):
        return json({"error": "Invalid signature"}, status=400)

    transaction_id = data["transaction_id"]
    user_id = data["user_id"]
    account_id = data["account_id"]
    amount = float(data["amount"])

    async for db in get_db():
        # Проверка дубликата
        existing = (await db.execute(
            select(Payment).where(Payment.transaction_id == transaction_id)
        )).scalar_one_or_none()
        if existing:
            return json({"status": "already processed"})

        # Проверка существования пользователя
        user = (await db.execute(
            select(User).where(User.id == user_id)
        )).scalar_one_or_none()
        if not user:
            return json({"error": "User not found"}, status=404)

        # Проверка счета (принадлежит ли пользователю)
        account = (await db.execute(
            select(Account).where(
                Account.id == account_id,
                Account.user_id == user_id
            )
        )).scalar_one_or_none()

        if not account:
            account = Account(id=account_id, user_id=user_id, balance=0.0)
            db.add(account)

        # Начисление
        account.balance += amount

        # Сохранение платежа
        payment = Payment(
            transaction_id=transaction_id,
            account_id=account_id,
            user_id=user_id,
            amount=amount
        )
        db.add(payment)

        await db.commit()

        return json({"status": "success", "new_balance": account.balance})