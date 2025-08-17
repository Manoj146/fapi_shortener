import hashlib, random, string
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str):
    return pwd_context.verify(plain, hashed)

def generate_code(length: int = 6):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))
