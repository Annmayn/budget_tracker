import hashlib
import secrets
from base64 import b64decode, b64encode

# One of the scrypt settings OWASP lists. Each hash takes 32 MiB of memory.
SCRYPT_N = 2**15
SCRYPT_R = 8
SCRYPT_P = 3
SCRYPT_MAX_MEMORY = 64 * 1024 * 1024


def scrypt_key(password: str, salt: bytes, n: int, r: int, p: int) -> bytes:
    return hashlib.scrypt(
        password.encode(), salt=salt, n=n, r=r, p=p, maxmem=SCRYPT_MAX_MEMORY
    )


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    key = scrypt_key(password, salt, SCRYPT_N, SCRYPT_R, SCRYPT_P)
    # The settings are stored too, so they can be raised without breaking old hashes.
    parts = [SCRYPT_N, SCRYPT_R, SCRYPT_P, b64encode(salt).decode()]
    return "$".join(["scrypt", *map(str, parts), b64encode(key).decode()])


def verify_password(password: str, password_hash: str) -> bool:
    _, n, r, p, salt, key = password_hash.split("$")
    actual = scrypt_key(password, b64decode(salt), int(n), int(r), int(p))
    return secrets.compare_digest(actual, b64decode(key))


def hash_token(token: str) -> str:
    # A fast hash is enough, because a random token cannot be guessed like a password.
    return hashlib.sha256(token.encode()).hexdigest()
