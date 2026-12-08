import json
import getpass
from pathlib import Path
from utils import hash_password
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
USER_FILE = DATA_DIR / "user.json"

def encrypt_data(data, public_key):
    return public_key.encrypt(
        data.encode("utf-8"),
        padding.OAEP(
            mgf=padding.MGF1(hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

def add(private_key):
    print("Enter Full Name: ")
    full_name = input()

    print("Enter Email Address: ")
    email = input()

    if not full_name or not email or "@" not in email:
        print("Invalid name or email address.")
        return

    data_list = json.dumps({"full_name": full_name, "email": email})
    ciphertext = encrypt_data(data_list, private_key.public_key())
    dSignature = private_key.sign(ciphertext, PSS, hashes.SHA3_512())

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    contact_file.write_text(json.dumps({"ciphertext": base64.b64encode(ciphertext).decode("ascii"), "signature": base64.b64encode(dSignature).decode("ascii")}, indent=4))

    contact_file.chmod(0o600)


def list():
    print("Listing contacts...")



def send():



def exit():
    print("Exiting the contacts module.")











