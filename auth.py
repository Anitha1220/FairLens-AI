import bcrypt
from database import SessionLocal, User

def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def verify_password(password, hashed):
    return bcrypt.checkpw(password.encode(), hashed.encode())

def register_user(username, password):
    db = SessionLocal()
    existing = db.query(User).filter(User.username == username).first()

    if existing:
        db.close()
        return False

    user = User(
        username=username,
        password=hash_password(password)
    )

    db.add(user)
    db.commit()
    db.close()
    return True

def login_user(username, password):
    db = SessionLocal()
    user = db.query(User).filter(User.username == username).first()
    db.close()

    if not user:
        return None

    if verify_password(password, user.password):
        return user

    return None
