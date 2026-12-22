import getpass
from portal.db import users
from portal.security import hash_password

name = input("Admin name: ").strip()
email = input("Admin email: ").strip().lower()
password = getpass.getpass("Admin password (8+ characters): ")
if len(password) < 8:
    raise SystemExit("Password must be at least 8 characters.")
if users.find_one({"email": email}):
    raise SystemExit("An account with this email already exists.")
users.insert_one({"name": name, "email": email, "password_hash": hash_password(password),
                  "role": "admin", "phone": "", "education": "", "skills": "", "cv": ""})
print("Admin account created. Login at /login/.")
