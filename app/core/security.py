from bcrypt import hashpw, checkpw, gensalt

def hash_password(password: str) -> str:
    salt = gensalt()

    hashed_password = hashpw(password.encode("utf-8"), salt)

    return hashed_password.decode("utf-8")

def verify_password(password: str, password_hash: str) -> bool:
    try:
        return checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False


