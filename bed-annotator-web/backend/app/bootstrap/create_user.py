from __future__ import annotations

import getpass

from sqlalchemy import select

from app.auth.passwords import hash_password
from app.db import Base, SessionLocal, engine
from app.models.user import User


def main() -> None:
    Base.metadata.create_all(bind=engine)

    username = input("username: ").strip()
    password = getpass.getpass("password: ").strip()

    if not username or not password:
        raise SystemExit("username and password are required")

    with SessionLocal() as session:
        existing_user = session.execute(select(User).where(User.username == username)).scalar_one_or_none()
        if existing_user is not None:
            raise SystemExit(f"user '{username}' already exists")

        user = User(username=username, password_hash=hash_password(password), is_active=True)
        session.add(user)
        session.commit()

    print(f"created user: {username}")


if __name__ == "__main__":
    main()
