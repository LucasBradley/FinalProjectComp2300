import json
import getpass
from pathlib import Path
from utils import hash_password
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
user_file = DATA_DIR / "user.json"
private_key_file = DATA_DIR / "private_key.pem"
csr_file = DATA_DIR / "csr.pem"

def is_user_registered():
    if not user_file.exists():
        return False
    try:
        with open(user_file, 'r') as f:
            user_data = json.load(f)
        return all(key in user_data for key in[
            "full_name", "email", "password", "private_key", "certificate_request"
        ])
    except (json.JSONDecodeError, KeyError):
        return False

def generate_identity(email, password):
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    encrypted_private_key = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.BestAvailableEncryption(
            password.encode("utf-8")
        )
    )

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    private_key_file.write_bytes(encrypted_private_key)

    private_key_file.chmod(0o600)

    csr = (
        x509.CertificateSigningRequestBuilder()
        .subject_name(x509.Name([
            x509.NameAttribute(x509.NameOID.COMMON_NAME, email),
        ])).sign(private_key, hashes.SHA256())
    )

    csr_file.write_bytes(
        csr.public_bytes(serialization.Encoding.PEM)
    )

def register_user():
    print("\n--- SecureDrop Registration ---")
    full_name = input("Enter Full Name: ").strip()
    email = input("Enter Email Address: ").strip().lower()

    if not full_name or not email or "@" not in email:
        print("Invalid name or email address.")
        return

    password = getpass.getpass("Enter Password: ")
    confirm_password = getpass.getpass("Re-enter Password: ")

    if password != confirm_password:
        print("Passwords do not match.")
        return

    if len(password) < 8:
        print("Password must be at least 8 characters.")
        return

    password_data = hash_password(password)

    try:
        generate_identity(email, password)
    except Exception as error:
        print(f"Registration failed: {error}")
        return

    user_data = {
        "full_name": full_name,
        "email": email,
        "password": password_data,
        "private_key": "private_key.pem",
        "certificate_request": "user.csr"
    }

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with open(user_file, "w") as file:
        json.dump(user_data, file, indent=4)

    print("\nPasswords Match.")
    print("User Registered.")