# ==========================================================
# CTF UTILITY TOOLKIT - FLAG HASHING
# ==========================================================
#
# This file handles hashing of CTF flags.
#
# We NEVER store the real flag in PostgreSQL.
#
# Example:
#
#     CTF{hello_world}
#          ↓
#       SHA-256
#          ↓
#     64-character hash
#
# When a participant submits a flag, we hash their submission
# and compare it with the stored hash.
# ==========================================================
import hashlib

def hash_flag(flag: str)-> str:

    flag = flag.strip() #remove accidental spacing

    flag_hash=hashlib.sha256(flag.encode("utf-8")).hexdigest()

    return flag_hash


# ==========================================================
# VERIFY FLAG
# ==========================================================
# Compares a submitted flag against a previously stored hash.
# ==========================================================
def verify_flag(flag:str, flag_hash:str) ->bool:
    submitted_hash = hash_flag(flag)# Hash the submitted flag using the same method.

    return submitted_hash == flag_hash
