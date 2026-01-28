from sanic import Blueprint, json
from sanic.request import Request
from sqlalchemy import select, delete
from app.database import get_db
from app.models import User, Account
from app.auth import hash_password, verify_password

admin_bp = Blueprint("admin", url_prefix="/admin")


@admin_bp.post("/login")
async def admin_login(request: Request):
    data = request.json
    email = data.get("email")
    password = data.get("password")
    async for db in get_db():
        user = (await db.execute(select(User).where(User.email == email, User.is_admin == 1))).scalar_one_or_none()
        if user and verify_password(password, user.password_hash):
            return json({
                "id": user.id,
                "email": user.email,
                "full_name": user.full_name
            })
        return json({"error": "Invalid admin credentials"}, status=401)


@admin_bp.get("/me")
async def admin_me(request: Request):
    admin_id = request.headers.get("X-User-ID")
    if not admin_id:
        return json({"error": "Unauthorized"}, status=401)

    async for db in get_db():
        admin = (await db.execute(
            select(User).where(User.id == int(admin_id), User.is_admin == 1)
        )).scalar_one_or_none()
        if not admin:
            return json({"error": "Admin not found"}, status=404)
        return json({
            "id": admin.id,
            "email": admin.email,
            "full_name": admin.full_name
        })


@admin_bp.get("/users")
async def list_users(request: Request):
    async for db in get_db():
        users = (await db.execute(select(User))).scalars().all()
        result = []
        for u in users:
            accounts = (await db.execute(select(Account).where(Account.user_id == u.id))).scalars().all()
            result.append({
                "id": u.id,
                "email": u.email,
                "full_name": u.full_name,
                "accounts": [{"id": a.id, "balance": a.balance} for a in accounts]
            })
        return json(result)


@admin_bp.post("/users")
async def create_user(request: Request):
    data = request.json
    async for db in get_db():
        new_user = User(
            email=data["email"],
            full_name=data["full_name"],
            password_hash=hash_password(data["password"]),
            is_admin=0
        )
        db.add(new_user)
        await db.commit()
        return json({"id": new_user.id}, status=201)


@admin_bp.put("/users/<user_id:int>")
async def update_user(request: Request, user_id: int):
    data = request.json
    async for db in get_db():
        user = (await db.execute(select(User).where(User.id == user_id))).scalar_one_or_none()
        if not user:
            return json({"error": "Not found"}, status=404)
        user.email = data.get("email", user.email)
        user.full_name = data.get("full_name", user.full_name)
        if "password" in data:
            user.password_hash = hash_password(data["password"])
        await db.commit()
        return json({"status": "updated"})


@admin_bp.delete("/users/<user_id:int>")
async def delete_user(request: Request, user_id: int):
    async for db in get_db():
        await db.execute(delete(User).where(User.id == user_id))
        await db.commit()
        return json({"status": "deleted"})