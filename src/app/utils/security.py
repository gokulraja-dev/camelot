from pwdlib import PasswordHash

password_hasher = PasswordHash.recommended()

# Method to hash a password using the recommended hashing algorithm.
def hash_password(password: str) -> str:
    return password_hasher.hash(password)

# Method to verify a password against a hashed password.
def verify_password(password: str, hashed_password: str) -> bool:
    return password_hasher.verify(password, hashed_password)