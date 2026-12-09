from argparse import ArgumentParser
from getpass import getpass

from auth_utils import password_hash
from database import SessionLocal
from models import User


def main():
    parser = ArgumentParser(description="Создать учётную запись администратора.")
    parser.add_argument("username")
    username = parser.parse_args().username.strip()
    if not 1 <= len(username) <= 50:
        parser.error("Логин должен содержать от 1 до 50 символов.")

    with SessionLocal() as db:
        if db.query(User).filter_by(username=username).first():
            parser.error("Этот логин уже занят.")

        password = getpass("Пароль администратора: ")
        if not 8 <= len(password) <= 256:
            parser.error("Пароль должен содержать от 8 до 256 символов.")
        if password != getpass("Повторите пароль: "):
            parser.error("Пароли не совпадают.")

        db.add(User(username=username, password_hash=password_hash.hash(password), is_admin=True))
        db.commit()
    print(f"Администратор {username} создан.")


if __name__ == "__main__":
    main()
