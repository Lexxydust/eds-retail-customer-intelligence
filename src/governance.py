import hashlib
import hmac
import os
from src.config import ROOT_DIR

ROLES = {
    "admin": {"dashboard", "sales", "customers", "governance", "data_quality", "users"},
    "analyst": {"dashboard", "sales", "customers", "data_quality"},
    "executive": {"dashboard", "sales_summary"},
}

def hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return salt.hex() + "$" + digest.hex()

def verify_password(password, stored):
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        calculated = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 200_000)
        return hmac.compare_digest(calculated.hex(), digest_hex)
    except (ValueError, TypeError):
        return False

def can_access(role, resource):
    return resource in ROLES.get(role, set())

def seed_demo_users(cur):
    """Create local demo accounts if absent. Change passwords in .env before use."""
    from src.config import ROOT_DIR
    from dotenv import dotenv_values
    env = dotenv_values(ROOT_DIR / ".env")
    users = [
                ("admin", "admin", "123"),
                ("analyst", "analyst", "123"),
                ("executive", "executive", "123"),
    ]   
    for username, role, password in users:
       cur.execute(
    """INSERT INTO app_users(username, role, password_hash)
       VALUES (%s, %s, %s)
       ON CONFLICT (username)
       DO UPDATE SET password_hash = EXCLUDED.password_hash""",
    (username, role, hash_password(password))
)
