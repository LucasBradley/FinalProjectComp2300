from registration import register_user, is_user_registered
from login import login_user
from contacts import add
from listing import list_contacts, start_listener


def main():

    if not is_user_registered():

        print("No users are registered with this client.")
        choice = input("Would you like to register a new user? (y/n): ").strip().lower()
        if choice == 'y':
            register_user()
        elif choice == 'n':
            print("Exiting the program.")
            return
        else:
            print("Invalid choice. Exiting the program.")
            return
    else:
        print("User is already registered. Proceeding to the main application.")
        # login start
        session = login_user()

        if session is None:
            print("Login failed. Exiting the program.")
            return
        print("Login successful")
        start_listener(session["private_key"], session["email"], session["full_name"])
        while True:
            print("\n--- SecureDrop Main Menu ---")
            print("1. Add New Contact")
            print("2. List Contacts")
            print("3. Exit")
            choice = input("Enter your choice (1-2): ").strip()

            if choice == "1":
                add(session["private_key"])
            elif choice == "2":
                list_contacts(
                    session["private_key"],
                    session["email"],
                    session["full_name"]
                )
            
            elif choice == "3":
                session["private_key"] = None
                session = None
                print("Exiting SecureDrop.")
                break
            else:
                print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
