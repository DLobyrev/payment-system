# Payment System API

Система управления платежами с вебхуками для пополнения счетов.

## Запуск
### Без Docker
```powershell
Установите Python 3.10+
Создайте виртуальное окружение:
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows
 
 
Установите зависимости:
pip install -r requirements.txt
 
Запустите PostgreSQL локально (порт 5432, логин/пароль: user/password, БД: payment_db)

Создайте базу данных:
psql -U ваш_логин -c "CREATE DATABASE payment_db;"

Запустите приложение:
$env:DATABASE_URL="postgresql+asyncpg://user:password@localhost:5432/payment_db"  # Windows
python app/main.py
```
```bash
export DATABASE_URL="postgresql+asyncpg://user:password@localhost:5432/payment_db"  # Linux/Mac
python -m app.main
```
 ____
### Если запускать с Докер compose:
Установите Docker и Docker Compose,
в корне проекта выполните:
```powershell
docker-compose up --build
```
Приложение будет доступно на http://localhost:8000
 
### Учётные записи по умолчанию
#### **Администратор:**
- Email: admin@example.com
- Пароль: admin123
#### **Пользователь:**
- Email: user@example.com
- Пароль: user123
 
### Проверка вебхука
Пример запроса:
```powershell
curl -X POST http://localhost:8000/api/v1/webhook/payment \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "5eae174f-7cd0-472c-bd36-35660f00132b",
    "user_id": 2,
    "account_id": 1,
    "amount": 100,
    "signature": "48c42941e65822114a136ec0bee75b12644347407a47c897989a8329d39bb62e"
  }'
```
```bash
curl -X POST http://localhost:8000/api/v1/webhook/payment \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "5eae174f-7cd0-472c-bd36-35660f00132b",
    "user_id": 2,
    "account_id": 1,
    "amount": 100,
    "signature": "48c42941e65822114a136ec0bee75b12644347407a47c897989a8329d39bb62e"
  }'
```
##### Подпись рассчитана для secret_key = gfdmhghif38yrf9ew0jkf32.
____
### Задание выполнено в полном объёме:

+ Асинхронность — через Sanic + SQLAlchemy async
+ REST API — все CRUD-операции
+ Безопасность — хеширование паролей, подпись вебхука
+ Идемпотентность — уникальность transaction_id
+ Docker Compose — готов к развёртыванию
+ Демо-данные — созданы при старте
