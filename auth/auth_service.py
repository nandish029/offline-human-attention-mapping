import hashlib
from database.queries import execute_write, execute_read
from auth.user_model import User

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def validate_input(username, password):
    if not username or not password:
        return "Username and password cannot be empty."
    if not username.isalnum() or not password.isalnum():
        return "Only letters and numbers are allowed (no spaces or special characters)."
    return None

def register(username, password):
    err = validate_input(username, password)
    if err: return None, err
    
    pwd_hash = hash_password(password)
    try:
        user_id = execute_write("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, pwd_hash))
        return User(id=user_id, username=username), None
    except Exception:
        return None, "Username already exists."

def login(username, password):
    err = validate_input(username, password)
    if err: return None, err
    
    pwd_hash = hash_password(password)
    row = execute_read("SELECT id, username FROM users WHERE username=? AND password_hash=?", (username, pwd_hash), True)
    if row:
        return User(id=row["id"], username=row["username"]), None
    return None, "Invalid credentials."