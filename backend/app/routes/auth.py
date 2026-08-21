from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.auth import (
    UserRegisterRequest,
    UserLoginRequest,
    UserResponse,
    TokenResponse
)
from app.services.auth_service import (
    register_user,
    authenticate_user,
    create_access_token,
    create_refresh_token,
    refresh_access_token
)
from app.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Phase 6 & 7 Authentication"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user_endpoint(
    body: UserRegisterRequest,
    db: Session = Depends(get_db)
):
    user = register_user(db, body)
    return UserResponse(
        userId=user.user_id,
        name=user.name,
        phone=user.phone,
        email=user.email,
        role=user.role,
        farmerId=user.farmer_id,
        isActive=user.is_active,
        createdAt=user.created_at
    )

@router.post("/login", response_model=TokenResponse, status_code=status.HTTP_200_OK)
def login_user_endpoint(
    body: UserLoginRequest,
    db: Session = Depends(get_db)
):
    user = authenticate_user(db, body.username, body.password)
    access_token = create_access_token(data={"user_id": user.user_id, "role": user.role, "sub": user.user_id})
    refresh_tok = create_refresh_token(data={"user_id": user.user_id, "role": user.role, "sub": user.user_id})
    user_res = UserResponse(
        userId=user.user_id,
        name=user.name,
        phone=user.phone,
        email=user.email,
        role=user.role,
        farmerId=user.farmer_id,
        isActive=user.is_active,
        createdAt=user.created_at
    )
    return TokenResponse(
        accessToken=access_token,
        tokenType="bearer",
        user=user_res
    )

@router.post("/refresh", status_code=status.HTTP_200_OK)
def refresh_token_endpoint(
    refreshToken: str = Body(..., embed=True),
    db: Session = Depends(get_db)
):
    return refresh_access_token(db, refreshToken)

@router.get("/me", response_model=UserResponse)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    return UserResponse(
        userId=current_user.user_id,
        name=current_user.name,
        phone=current_user.phone,
        email=current_user.email,
        role=current_user.role,
        farmerId=current_user.farmer_id,
        isActive=current_user.is_active,
        createdAt=current_user.created_at
    )
