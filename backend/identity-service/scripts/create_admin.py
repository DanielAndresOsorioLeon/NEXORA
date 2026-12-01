import os

from sqlalchemy import select

from app.db.database import SessionLocal, Base, engine
from app.models.user import User
from app.core.security import hash_password


Base.metadata.create_all(bind=engine)

email = os.environ["ADMIN_EMAIL"].lower()
password = os.environ["ADMIN_PASSWORD"]
full_name = os.getenv("ADMIN_NAME", "Administrador NEXORA")

if len(password) < 12:
    raise ValueError("La contraseña debe tener al menos 12 caracteres")

with SessionLocal() as db:

    existing = db.scalar(
        select(User).where(User.email == email)
    )

    if existing:
        print("El administrador ya existe")

    else:
        user = User(
            email=email,
            password_hash=hash_password(password),
            full_name=full_name,
            is_active=True
        )

        db.add(user)
        db.commit()

        print("Administrador creado correctamente")
