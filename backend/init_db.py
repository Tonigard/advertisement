"""
Скрипт для инициализации базы данных и создания начальных пользователей
"""
from app.database import engine, SessionLocal
from app import models
from app import auth

# Создание таблиц
models.Base.metadata.create_all(bind=engine)

# Создание начальных пользователей
db = SessionLocal()

# Проверка существования пользователей
admin = db.query(models.User).filter(models.User.username == "admin").first()
if not admin:
    admin = models.User(
        username="admin",
        hashed_password=auth.get_password_hash("admin123"),
        role="admin"
    )
    db.add(admin)
    print("Создан пользователь admin с паролем admin123")

analyst = db.query(models.User).filter(models.User.username == "analyst").first()
if not analyst:
    analyst = models.User(
        username="analyst",
        hashed_password=auth.get_password_hash("analyst123"),
        role="analyst"
    )
    db.add(analyst)
    print("Создан пользователь analyst с паролем analyst123")

db.commit()
db.close()

print("База данных инициализирована!")

