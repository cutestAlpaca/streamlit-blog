import bcrypt
from typing import Optional
import db

def hash_password(password: str) -> str:
    pw = password.encode("utf-8")
    h = bcrypt.hashpw(pw, bcrypt.gensalt())
    return h.decode("utf-8")

def check_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        return False

def register_user(username: str, password: str) -> (bool, str):
    if db.get_user_by_username(username):
        return False, "用户名已存在"
    hashed = hash_password(password)
    uid = db.create_user(username, hashed)
    return True, f"注册成功，用户 id={uid}"

def login_user(username: str, password: str) -> (bool, Optional[dict]):
    user = db.get_user_by_username(username)
    if not user:
        return False, None
    if not check_password(password, user["password_hash"]):
        return False, None
    # remove password_hash before returning
    user = dict(user)
    user.pop("password_hash", None)
    return True, user