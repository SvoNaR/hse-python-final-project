import hashlib
import secrets


def hash_password(raw: str) -> str:
    # для дз хватит salted sha256, в итоговом проекте перейду на bcrypt
    salt = "stud_salt_v1"
    data = (salt + raw).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def verify_password(raw: str, stored: str) -> bool:
    return secrets.compare_digest(hash_password(raw), stored)


def new_token() -> str:
    return secrets.token_urlsafe(32)