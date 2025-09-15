# auth.py
# created by Ilayda Zehra Yilmaz

import os
from datetime import datetime, timedelta, timezone

from backend.app.db import SessionMaker
from backend.app.models import User, UserRole
from backend.app.schemas import CreateUser, Login, AuthToken, UserResponse

from sqlalchemy.orm import Session
from jose import jwt, JWTError
from passlib.hash import bcrypt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials


#configuration for authentication (JWT)
SECRET_KEY = "7f6c2a3f9e2c441eff2abca6b8c1a89a90b7b82f64f59c6e4c7d35e5f5bcd0a1" #random secret key
ACCESS_TOKEN_EXPIRATION_MIN = int(os.getenv("ACCESS_TTL_MIN", "60"))  # 1 hour default expiration
ALGORITHM = "HS256"

#utility funcs
def hash_password(password: str):

    password_hash = bcrypt.hash(password)
    return password_hash

def verify_hashed_password(password: str, hashed: str):

    verify_password_hash = bcrypt.verify(password, hashed)
    return verify_password_hash

def encode_access_token(subject: str, *, minutes: int = ACCESS_TOKEN_EXPIRATION_MIN):

    expire = datetime.now(timezone.utc) + timedelta(minutes=minutes)
    payload = {"sub": subject, "exp": expire}
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

    return token

def decode_access_token(token: str):

    decoded_token = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    return decoded_token


#dependencies: 
bearer = HTTPBearer(auto_error=True)

def get_db():
    db = SessionMaker()
    try:
        yield db
    finally:
        db.close()

def get_current_user(token: HTTPAuthorizationCredentials = Depends(bearer), db: Session = Depends(get_db),):
    try:
        payload = decode_access_token(token.credentials)
        email = (payload.get("sub") or "").lower()
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid access token")

    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user

#admin control dep
def admin_required(user: User = Depends(get_current_user)):

    if user.user_role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin privileges required")
    return user

#routing auths
router = APIRouter(prefix="/auth", tags=["auth"])

# signup route: POST /auth/signup
@router.post("/signup", response_model=UserResponse, status_code=201)
def signup(body: CreateUser, db: Session = Depends(get_db)):

    email = body.email.lower() #lowercase email

    #check user exists
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Already registered email")

    #add user 
    user = User(email=email, password_hash=hash_password(body.password), user_role=UserRole.AGENT) # in public signup, only agent (regular users) are created
    db.add(user)
    db.commit()
    db.refresh(user)

    return user

# login route: POST /auth/login
@router.post("/login", response_model=AuthToken)
def login(body: Login, db: Session = Depends(get_db)):
    email = body.email.lower()

    # check user exists
    user = db.query(User).filter(User.email == email).first()
    # don't leak which part is wrong in auth (security)
    if not user or not verify_hashed_password(body.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = encode_access_token(subject=user.email)

    return AuthToken(access_token=token)
