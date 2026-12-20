# ==========================================================
# PASSWORD HASHING
# ==========================================================
# This file contains the functions responsible for safely
# hashing passwords and checking passwords during login.
#
# We NEVER store the user's original password in PostgreSQL.
# ==========================================================
from passlib.context import CryptContext

# ----------------------------------------------------------
# PASSWORD HASHING CONFIGURATION
# ----------------------------------------------------------
# bcrypt is a password-hashing algorithm designed for
# storing passwords securely.
#
# "deprecated='auto'" tells Passlib to automatically handle
# older hashing schemes if we ever change algorithms later.
# ----------------------------------------------------------
pwd_context = CryptContext(
    schemes=['bcrypt'],
    deprecated="auto"
)

# ----------------------------------------------------------
# HASH PASSWORD
# ----------------------------------------------------------
# This receives the user's plain-text password and returns
# a secure hash that we can store in PostgreSQL.
# ----------------------------------------------------------

def hash_password(password: str) -> str:

    # Convert the password into a bcrypt hash.
    return pwd_context.hash(password)

# ----------------------------------------------------------
# VERIFY PASSWORD
# ----------------------------------------------------------
# During login, the user provides their password again.
#
# We compare that password against the stored hash.
#
# True  → password is correct
# False → password is incorrect
# ----------------------------------------------------------
def verify_password(password: str, password_hash: str) -> bool:

    return pwd_context.verify(password, password_hash) # Check whether the supplied password matches the hash.
