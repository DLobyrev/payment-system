import os
from typing import Final

SECRET_KEY: Final[str] = os.getenv("SECRET_KEY", "gfdmhghif38yrf9ew0jkf32")
DATABASE_URL: Final[str] = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://user:password@db:5432/payment_db"
)

# Учётные данные по умолчанию
DEFAULT_ADMIN_EMAIL = "admin@example.com"
DEFAULT_ADMIN_PASSWORD = "admin123"
DEFAULT_USER_EMAIL = "user@example.com"
DEFAULT_USER_PASSWORD = "user123"
DEFAULT_USER_NAME = "Test User"