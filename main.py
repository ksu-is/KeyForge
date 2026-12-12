import base64
import json
import os
import secrets
import string
from cryptography.fernet import Fernet, InvalidToken
import hashlib

special = "!@#$%&*-_+?~." 

# check password against security rules
def check_password(password):
    length = len(password) >= 10
    hasupper = any(i.isupper() for i in password)
    haslower = any(i.islower() for i in password)
    hasdigit = any(i.isdigit() for i in password)
    hasspecial = any(i in special for i in password)

    return {
        "length" : length,
        "upper": hasupper,
        "lower": haslower,
        "number": hasdigit,
        "special": hasspecial} #this returen 


def generate_password(length=10):
    if length < 10 or length > 20:
        raise ValueError("Password must be between 10 and 20 characters long.")

    # all the possible characters of the password
    characters = string.ascii_letters + string.digits + special

    # start off the password with at least 1 of every necessary character type
    pswd = [
        secrets.choice(string.ascii_uppercase),
        secrets.choice(string.ascii_lowercase),
        secrets.choice(string.digits),
        secrets.choice(special)
    ]

    for i in range(length - 4): # -4 because there are already 4 values
        pswd.append(secrets.choice(characters))

    # shuffle up the characters to make the password structure less guessable
    secrets.SystemRandom().shuffle(pswd)
    return "".join(pswd)

# encryption and decrytpion functions from the reference project
def encrypt_password(password: str, key: bytes) -> str:
    """Encrypt a password string using AES (Fernet)."""
    f = Fernet(key)
    return f.encrypt(password.encode()).decode()
 
def decrypt_password(encrypted_password: str, key: bytes) -> str:
    """Decrypt an AES encrypted password string."""
    f = Fernet(key)
    return f.decrypt(encrypted_password.encode()).decode()

# this function generates a key from the master password and salt using PBKDF2 HMAC with SHA256
def generate_key(master_password, salt):
    key = hashlib.pbkdf2_hmac(
        "sha256",
        master_password.encode(),
        salt,
        600000 # number of iterations to make brute force attacks more difficult
    )

    return base64.urlsafe_b64encode(key)

# function to save the master password and salt to a json file
def save_master(master_password):
    salt = os.urandom(16)
    key = generate_key(master_password, salt)

    verification = encrypt_password("KeyForge", key) # KeyForge is used as a verification string to check if the master password is correct

    data = {
        "salt": base64.b64encode(salt).decode(),
        "verification": verification
    }

    with open("master.json", "x") as file:
        json.dump(data, file, indent=4)

# verify the master password by decrypting the verification string and checking if it matches KeyForge
def verify_master(master_password):
    with open("master.json", "r") as file:
        data = json.load(file)

    salt = base64.b64decode(data["salt"])
    key = generate_key(master_password, salt)

    try:
        verification = decrypt_password(data["verification"], key)
        return verification == "KeyForge"
    except InvalidToken:
        return False

# check if the master password is already set by checking if the master.json file exists
def master_exists():
    return os.path.isfile("master.json")

# unlock the vault by generating the key from the master password and salt
def unlock_vault(master_password):
    if not verify_master(master_password):
        return None 

    with open("master.json", "r") as file:
        data = json.load(file)

    salt = base64.b64decode(data["salt"])
    key = generate_key(master_password, salt)

    return key

# check if the master.json file exists, if it does not, delete the vault.csv file to prevent errors
def check_vault():
    if not os.path.isfile("master.json"):
        if os.path.isfile("vault.csv"):
            os.remove("vault.csv")