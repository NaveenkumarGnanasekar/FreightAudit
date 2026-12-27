import hashlib, hmac, os, time
import jwt

SECRET = os.environ["SECRET_KEY"]

def hash_password(pw: str, salt: bytes | None = None) -> str:
    salt = salt or os.urandom(16)
    return salt.hex() + ":" + hashlib.scrypt(pw.encode(), salt=salt, n=2**14, r=8, p=1).hex()

def verify_password(pw: str, stored: str) -> bool:
    return hmac.compare_digest(hash_password(pw, bytes.fromhex(stored.split(":")[0])), stored)

def make_token(email: str) -> str:
    return jwt.encode({"sub": email, "exp": int(time.time()) + 8 * 3600}, SECRET, algorithm="HS256")

def read_token(token: str) -> str:
    return jwt.decode(token, SECRET, algorithms=["HS256"])["sub"]
