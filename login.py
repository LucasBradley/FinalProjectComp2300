import json
import getpass
from pathlib import Path
from utils import verify_password
from cryptography.hazmat.primitives import serialization

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
USER_FILE = DATA_DIR / "user.json"

def login_user():
    print("\n--- SecureDrop Login ---")
    if not USER_FILE.exists():
        print("No registered user found. Please register first.")
        return None
    
    with open(USER_FILE, 'r') as f:
        user_data = json.load(f)
    
    email = input("Enter Email Address: ").strip().lower()
    password = getpass.getpass("Enter Password: ")

    if email != user_data["email"]:
        print("Email and Password Combination Invalid.")
        return None

    if not verify_password(password, user_data["password"]):
        print("Email and Password Combination Invalid.")
        return None

    private_key_file = DATA_DIR / user_data["private_key"]

    try:
        with open(private_key_file, 'rb') as key_file:
            encrypted_key = key_file.read()

        private_key = serialization.load_pem_private_key(
            encrypted_key,
            password=password.encode(),
        )
    except (ValueError, FileNotFoundError, TypeError):
        print("Failed to load the private key. Ensure the password is correct and the key file exists.")
        return None

    session = {
        "full_name": user_data["full_name"],
        "email": user_data["email"],
        "private_key": private_key
    }
    del password

    print(f"\nWelcome to SecureDrop, {session['full_name']}!")

    return session
