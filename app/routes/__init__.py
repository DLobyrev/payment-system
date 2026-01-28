from sanic import Blueprint
from app.routes.user import user_bp
from app.routes.admin import admin_bp
from app.routes.webhook import webhook_bp

api_v1 = Blueprint.group(user_bp, admin_bp, webhook_bp, url_prefix="/api/v1")