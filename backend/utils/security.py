from passlib.context import CryptContext

# 告诉 passlib：用 bcrypt 算法，旧的加密方式标记为过时
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_hash_password(password: str) -> str:
    """把明文密码变成不可逆的哈希串"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """登录时校验：明文和库里的哈希对不对得上"""
    return pwd_context.verify(plain_password, hashed_password)
