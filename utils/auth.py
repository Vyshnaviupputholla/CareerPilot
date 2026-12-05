
import sqlite3
import hashlib
import secrets
from pathlib import Path


# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_FILE = BASE_DIR / "data" / "users.db"


# Create the users table
def create_database():

    DB_FILE.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_FILE)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            salt TEXT NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


# Convert password into a secure hash
def hash_password(password, salt=None):

    if salt is None:
        salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        200000
    )

    return salt.hex(), password_hash.hex()


# Register a new user
def register_user(name, email, password):

    create_database()

    salt, password_hash = hash_password(password)

    try:

        connection = sqlite3.connect(DB_FILE)

        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO users (name, email, salt, password_hash)
            VALUES (?, ?, ?, ?)
            """,
            (name, email.lower().strip(), salt, password_hash)
        )

        connection.commit()
        connection.close()

        return True, "Account created successfully!"

    except sqlite3.IntegrityError:

        return False, "This email is already registered."


# Verify login details
def login_user(email, password):

    create_database()

    connection = sqlite3.connect(DB_FILE)

    cursor = connection.cursor()

    cursor.execute(
        "SELECT name, salt, password_hash FROM users WHERE email = ?",
        (email.lower().strip(),)
    )

    user = cursor.fetchone()

    connection.close()

    if user is None:
        return False, None

    name, salt, stored_hash = user

    _, entered_hash = hash_password(
        password,
        bytes.fromhex(salt)
    )

    if secrets.compare_digest(entered_hash, stored_hash):
        return True, name

    return False, None
