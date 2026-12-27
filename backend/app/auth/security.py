import hashlib
import secrets
from base64 import b64encode

# One of the scrypt settings OWASP lists. Each hash takes 32 MiB of memory.
SCRYPT_N = 2**15
SCRYPT_R = 8
SCRYPT_P = 3
SCRYPT_MAX_MEMORY = 64 * 1024 * 1024


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    key = hashlib.scrypt(
        password.encode(),
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        maxmem=SCRYPT_MAX_MEMORY,
    )
    # The settings are stored too, so they can be raised without breaking old hashes.
    parts = [SCRYPT_N, SCRYPT_R, SCRYPT_P, b64encode(salt).decode()]
    return "$".join(["scrypt", *map(str, parts), b64encode(key).decode()])
