import base64
import json
import os
import secrets
import string
from crytography.fernet import Fernet
from dataclasses import dataclass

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
        "special": hasspecial}

check = check_password(password)
if all(check.values()):
    print("valid")
else:
    print("invalid")