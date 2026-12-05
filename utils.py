import hashlib
import secrets
import base64
import hmac


def hash_password(password):

    salt = secrets.token_bytes(16)

    password_hash = hashlib.scrypt(
        password.encode(),
        salt=salt,
        n=2**14,
        r=8,
        p=1,
        dklen=32
    )
    return {
        "algorithm": "scrypt",
        "salt": base64.b64encode(salt).decode(),
        "hash": base64.b64encode(password_hash).decode(),
        "n": 2**14,
        "r": 8,
        "p": 1
    }


def verify_password(password, stored_data):
    salt = base64.b64decode(stored_data["salt"])
    expected_hash = base64.b64decode(stored_data["hash"])

    actual_hash = hashlib.scrypt(
        password.encode(),
        salt=salt,
        n=stored_data["n"],
        r=stored_data["r"],
        p=stored_data["p"],
        dklen=len(expected_hash)
    )

    return hmac.compare_digest(actual_hash, expected_hash)