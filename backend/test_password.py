from app.core.password import hash_password, verify_password


# ----------------------------------------------------------
# CREATE A PASSWORD HASH
# ----------------------------------------------------------
password = 'test123'
password_hash = hash_password(password)

print(f'original: {password}')
print(f'hash: {password_hash}')

# ----------------------------------------------------------
# TEST CORRECT PASSWORD
# ----------------------------------------------------------
print('correct password:',verify_password(password, password_hash))

# ----------------------------------------------------------
# TEST INCORRECT PASSWORD
# ----------------------------------------------------------
print("incorrect password:", verify_password('wrong123',password_hash))