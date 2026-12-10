import json
import getpass
import base64
import secrets
import traceback
from pathlib import Path
from utils import hash_password
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
USER_FILE = DATA_DIR / "user.json"
contact_file = DATA_DIR / "contacts.json"
auth_data = b"SecureDrop Contacts"

def encrypt_data(data, public_key):
    return public_key.encrypt(
        data,
        padding.OAEP(
            mgf=padding.MGF1(hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

def load_contacts(private_key):
    if not contact_file.exists() or contact_file.stat().st_size == 0:
        return []
    encrypted_data = json.loads(contact_file.read_text())
    encrypted_key = base64.b64decode(encrypted_data["encrypted_key"], validate=True)
    nonce = base64.b64decode(encrypted_data["nonce"], validate=True)
    ciphertext = base64.b64decode(encrypted_data["ciphertext"], validate=True)
    signature = base64.b64decode(encrypted_data["signature"], validate=True)

    verify_data = json.dumps({
        "encrypted_key": encrypted_data["encrypted_key"],
        "nonce": encrypted_data["nonce"],
        "ciphertext": encrypted_data["ciphertext"]
    }, sort_keys=True, separators=(',', ':')).encode("utf-8")

    # Verify the signature before decrypting
    private_key.public_key().verify(
        signature,
        verify_data,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA3_512()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA3_512()
    )

    # Decrypt the AES key
    aes_key = private_key.decrypt(
        encrypted_key,
        padding.OAEP(
            mgf=padding.MGF1(hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    # Decrypt the contacts
    plaintext = AESGCM(aes_key).decrypt(nonce, ciphertext, auth_data)

    return json.loads(plaintext.decode("utf-8"))

def add(private_key):

    print("\n--- Add New Contact ---")
    print("Enter Full Name: ")
    full_name = input()

    print("Enter Email Address: ")
    email = input()

    if not full_name or not email or "@" not in email:
        print("Invalid name or email address.")
        return
    try:
        contacts = load_contacts(private_key)
        
        # add new contact to the list
        for c in contacts:
            if c["email"] == email:
                print("Contact with this email already exists.")
                return
        contacts.append({"full_name": full_name, "email": email})
        aes_key = secrets.token_bytes(32)
        nonce = secrets.token_bytes(12)
        plaintext = json.dumps(contacts).encode("utf-8")
        ciphertext = AESGCM(aes_key).encrypt(nonce, plaintext, auth_data)
        # encrypt the AES key with user public key
        encrypted_key = encrypt_data(
            aes_key,
            private_key.public_key()
        )
        data_to_sign = json.dumps({
            "encrypted_key": base64.b64encode(encrypted_key).decode("ascii"),
            "nonce": base64.b64encode(nonce).decode("ascii"),
            "ciphertext": base64.b64encode(ciphertext).decode("ascii")
        }, sort_keys=True, separators=(',', ':')).encode("utf-8")

        signature = private_key.sign(
            data_to_sign,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA3_512()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA3_512()
        )
        saved_data = {
            "encrypted_key": base64.b64encode(encrypted_key).decode("ascii"),
            "nonce": base64.b64encode(nonce).decode("ascii"),
            "ciphertext": base64.b64encode(ciphertext).decode("ascii"),
            "signature": base64.b64encode(signature).decode("ascii")
        }
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        contact_file.write_text(json.dumps(saved_data, indent=4))
        contact_file.chmod(0o600)
        print(f"Contact {full_name} <{email}> added successfully.")
    except Exception as e:
        print(f"Failed to add contact: {e}")
        traceback.print_exc()
















