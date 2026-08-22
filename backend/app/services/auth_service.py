import uuid
import datetime
from typing import Optional
import jwt
import bcrypt
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status

from app.config import settings
from app.models.user import User
from app.models.farmer import Farmer
from app.schemas.auth import UserRegisterRequest

def hash_password(password: str) -> str:
    pw_bytes = password.encode('utf-8')[:72]
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(pw_bytes, salt).decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        pw_bytes = plain_password.encode('utf-8')[:72]
        return bcrypt.checkpw(pw_bytes, hashed_password.encode('utf-8'))
    except Exception:
        return False

def create_access_token(data: dict, expires_delta: Optional[datetime.timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.datetime.utcnow() + expires_delta
    else:
        expire = datetime.datetime.utcnow() + datetime.timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.datetime.utcnow() + datetime.timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)

def decode_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired. Please login again.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials.",
            headers={"WWW-Authenticate": "Bearer"},
        )

def refresh_access_token(db: Session, refresh_token: str) -> dict:
    payload = decode_access_token(refresh_token)
    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token type."
        )
    user_id = payload.get("user_id") or payload.get("sub")
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer active or valid."
        )
    
    new_access_token = create_access_token(data={"sub": user.user_id, "user_id": user.user_id, "role": user.role})
    new_refresh_token = create_refresh_token(data={"sub": user.user_id, "user_id": user.user_id, "role": user.role})
    return {
        "accessToken": new_access_token,
        "refreshToken": new_refresh_token,
        "tokenType": "bearer",
        "expiresIn": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }

def generate_user_id() -> str:
    return f"USR-2026-{uuid.uuid4().hex[:6].upper()}"

def register_user(db: Session, req: UserRegisterRequest) -> User:
    role = req.role.upper() if req.role else "FARMER"
    if role not in ["FARMER", "OFFICER", "ADMIN"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid role specified. Must be FARMER, OFFICER, or ADMIN.")

    if req.phone:
        existing_phone = db.query(User).filter(User.phone == req.phone).first()
        if existing_phone:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User with this phone number already registered.")

    if req.email:
        existing_email = db.query(User).filter(User.email == req.email).first()
        if existing_email:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User with this email already registered.")

    farmer_id = req.farmerId
    if role == "FARMER":
        farmer = None
        if req.farmerId:
            farmer = db.query(Farmer).filter(Farmer.farmer_id == req.farmerId).first()
        elif req.phone:
            farmer = db.query(Farmer).filter(Farmer.phone == req.phone).first()

        if not farmer:
            fid = req.farmerId or f"FAR-2026-{uuid.uuid4().hex[:6].upper()}"
            farmer = Farmer(
                farmer_id=fid,
                name=req.name,
                phone=req.phone or f"90000{uuid.uuid4().hex[:5]}",
                district=req.district or "Andhra Pradesh",
                mandal=req.mandal or "Central",
                village=req.village or "Main"
            )
            db.add(farmer)
            try:
                db.flush()
            except IntegrityError:
                db.rollback()
                farmer = db.query(Farmer).filter(Farmer.phone == req.phone).first()

        if farmer:
            farmer_id = farmer.farmer_id

    hashed_pw = hash_password(req.password)
    user_id = generate_user_id()

    user = User(
        user_id=user_id,
        name=req.name,
        phone=req.phone,
        email=req.email,
        password_hash=hashed_pw,
        role=role,
        farmer_id=farmer_id,
        is_active=True
    )
    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User with this phone/email already registered.")

    return user

def authenticate_user(db: Session, username: str, password: str) -> User:
    user = db.query(User).filter(
        (User.phone == username) |
        (User.email == username) |
        (User.user_id == username) |
        (User.farmer_id == username)
    ).first()

    if not user:
        farmer = db.query(Farmer).filter(Farmer.phone == username).first()
        if farmer:
            user = db.query(User).filter(User.farmer_id == farmer.farmer_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect phone/email/user_id or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is inactive. Please contact system administrator.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect phone/email/user_id or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user
