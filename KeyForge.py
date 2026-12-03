import base64
import json
import os
import secrets
import string
from crytography.fernet import Fernet
from dataclasses import dataclass

special = "!@#$%&*-_+?~." 

# check password against security rules
def check_password(password: str):
    length = len(password) >= 10
    hasupper = False
    for i in password:
        if i.isupper():
            hasupper = True
    haslower = False
    for i in password:
        if i.islower():
            haslower = True
    for i in password:
        if i.isdigit():
            hasdigit = True
    for i in password:
        if i in special:
            hasspecial = True
