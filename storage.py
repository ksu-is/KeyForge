import csv
import os
from dataclasses import dataclass
from KeyForge import encrypt_password, decrypt_password

DB_FILE = os.path.join(os.path.dirname(__file__), "vault.csv")

# groups the credentials together in a dataclass for easier handling
@dataclass
class Credential:
    service: str
    username: str
    password: str

# function to encrypt and save the credentials to a csv file
def save_data(credentials, key):
    with open(DB_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["service", "username", "password"]) # sets column headers

        for account in credentials:
            encrypted = encrypt_password(account.password, key)

            writer.writerow([
                account.service,
                account.username,
                encrypted
            ])

# function to load and decrypt the credentials from a csv file
def load_data(key):
    credentials = []

    try:
        with open(DB_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                password = decrypt_password(row["password"], key)

                account = Credential(
                    service=row["service"],
                    username=row["username"],
                    password=password
                )

                credentials.append(account)

    except FileNotFoundError:
        return []

    return credentials

# function to add a new credential or update an existing one in the csv file
def add_or_update_credential(account, key):
    credentials = load_data(key)
    # check if the account already exists in the credentials list, if it does, update the password, otherwise add the new account
    for saved in credentials:
        if (saved.service.lower() == account.service.lower()
                and saved.username.lower() == account.username.lower()): 
            saved.password = account.password
            save_data(credentials, key)
            return

    credentials.append(account)
    save_data(credentials, key)


# function to search for credentials by service in the csv file
def search_credential(query, key):
    credentials = load_data(key)
    matches = []

    for account in credentials:
        if (query.lower() in account.service.lower()
                or query.lower() in account.username.lower()):
            matches.append(account)

    return matches

# function to delete a credential from the csv file
def delete_credential(service, username, key):
    credentials = load_data(key)

    remaining = [
        account for account in credentials
        if not (
            account.service.lower() == service.lower()
            and account.username.lower() == username.lower()
        )
    ]

    if len(remaining) == len(credentials):
        return False

    save_data(remaining, key)
    return True

# lastly, a function to list all saved credentials
def list_all_credentials(key):
    credentials = load_data(key)

    return [
        (account.service, account.username)
        for account in credentials
    ]

