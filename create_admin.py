import getpass
import os
from datetime import datetime, timezone
from uuid import uuid4

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "jobify.settings")

import django
django.setup()

from portal.models import User
from portal.security import hash_password

name = input("Admin name: ").strip()
email = input("Admin email: ").strip().lower()
password = getpass.getpass("Admin password (8+ characters): ")
if len(password) < 8:
    raise SystemExit("Password must be at least 8 characters.")
if User.objects.filter(email=email).exists():
    raise SystemExit("An account with this email already exists.")
User.objects.create(
    id=uuid4().hex[:24],
    name=name,
    email=email,
    password_hash=hash_password(password),
    role="admin",
    created_at=datetime.now(timezone.utc),
)
print("Admin account created. Login at /login/.")
