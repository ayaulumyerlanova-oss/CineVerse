import hashlib,secrets,hmac

def digest(s): return hashlib.sha256(s.encode()).hexdigest()
def hash_password(password):
    salt=secrets.token_hex(16)
    value=hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt),n=16384,r=8,p=1).hex()
    return salt+':'+value

def verify(password, stored):
    try:
        salt,expected=stored.split(':',1)
        actual=hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt),n=16384,r=8,p=1).hex()
        return hmac.compare_digest(actual,expected)
    except (ValueError,TypeError): return False
