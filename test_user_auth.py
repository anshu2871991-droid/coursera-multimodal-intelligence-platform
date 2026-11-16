
from backend.user_store import (
    create_user,
    authenticate_user
)

# Create test accounts
test_users = [
    ("test_educator", "EducatorTest123!", "educator"),
    ("test_admin", "AdminTest123!", "admin")
]

for username, password, role in test_users:
    try:
        create_user(username, password, role)
        print(f"{role} account created successfully")
    except Exception as error:
        print(f"{username}: {error}")

# Verify login
educator = authenticate_user(
    "test_educator",
    "EducatorTest123!"
)

admin = authenticate_user(
    "test_admin",
    "AdminTest123!"
)

print("Educator login:", educator is not None)
print("Admin login:", admin is not None)

if educator:
    print("Educator role:", educator["role"])

if admin:
    print("Admin role:", admin["role"])
