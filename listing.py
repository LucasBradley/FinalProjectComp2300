import json
import socket
import threading
from contacts import load_contacts

PORT = 50000
DISCOVERY = 5


def start_listener(private_key, email, full_name):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.bind(("", PORT))
    except OSError as e:
        print(f"Other cannot discover you {e}")
        return
    def respond():
        response = {"type": "response", "email": email, "full_name": full_name}
        while True:
            try:
                data, address = sock.recvfrom(4096)
                received = json.loads(data.decode("utf-8"))
                other_email = received.get("email", "").strip().lower()
                contacts = load_contacts(private_key) 
                known = {c["email"].strip().lower() for c in contacts}
                if received.get("type") == "discover" and other_email in known:
                    sock.sendto(json.dumps(response).encode("utf-8"), address)
            except Exception:
                continue

    threading.Thread(target=respond, daemon=True).start()

def list_contacts(private_key, email, full_name):
    print("\n--- Your Online Contacts ---")

    contacts = load_contacts(private_key)

    if not contacts:
        print("No Saved Contacts")
        return

    contact_emails = {
        c["email"].strip().lower()
        for c in contacts
    }

    email = email.strip().lower()

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

    try:
        sock.settimeout(DISCOVERY)

        message = {
            "type": "discover",
            "email": email,
            "full_name": full_name
        }

        sock.sendto(
            json.dumps(message).encode("utf-8"),
            ("255.255.255.255", PORT)
        )

        print("Searching for online contacts")
        online_contacts = {}

        while True:
            try:
                data, address = sock.recvfrom(4096)
                received = json.loads(data.decode("utf-8"))

                if received.get("type") == "discover":
                    other_email = received.get("email", "").strip().lower()

                    if not other_email or other_email == email:
                        continue

                    if other_email in contact_emails:
                        response = {
                            "type": "response",
                            "email": email,
                            "full_name": full_name
                        }

                        sock.sendto(
                            json.dumps(response).encode("utf-8"),
                            address
                        )

                elif received.get("type") == "response":
                    other_email = received.get("email", "").strip().lower()

                    if other_email in contact_emails:
                        online_contacts[other_email] = received.get(
                            "full_name", "Unknown"
                        )

            except socket.timeout:
                break

            except (json.JSONDecodeError, UnicodeDecodeError, TypeError):
                continue

        # Display online mutual contacts
        if online_contacts:
            for contact_email, name in online_contacts.items():
                print(f"{name} <{contact_email}>")
        else:
            print("No friends online")

    except OSError as e:
        print(f"Network Error: {e}")

    finally:
        sock.close()
