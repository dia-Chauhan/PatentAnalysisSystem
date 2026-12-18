from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db
from database_models import User
from auth import (
    hash_password,
    verify_password,
    create_access_token
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# ============================================================
# REQUEST MODELS
# ============================================================

class RegisterRequest(BaseModel):

    username: str
    password: str


class LoginRequest(BaseModel):

    username: str
    password: str


# ============================================================
# REGISTER
# ============================================================

@router.post("/register")
def register(
    request: RegisterRequest,
    db: Session = Depends(get_db)
):

    username = request.username.strip()

    password = request.password.strip()


    # Validate username

    if not username:

        raise HTTPException(
            status_code=400,
            detail="Username is required."
        )


    # Validate password

    if not password:

        raise HTTPException(
            status_code=400,
            detail="Password is required."
        )


    if len(password) < 6:

        raise HTTPException(
            status_code=400,
            detail="Password must contain at least 6 characters."
        )


    # Check existing user

    existing_user = db.query(User).filter(
        User.username == username
    ).first()


    if existing_user:

        raise HTTPException(
            status_code=400,
            detail="Username already exists."
        )


    # Hash password

    password_hash = hash_password(password)


    # Create user

    new_user = User(
        username=username,
        password_hash=password_hash
    )


    db.add(new_user)

    db.commit()

    db.refresh(new_user)


    return {

        "success": True,

        "message": "Account created successfully.",

        "username": new_user.username

    }


# ============================================================
# LOGIN
# ============================================================

@router.post("/login")
def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):

    username = request.username.strip()

    password = request.password


    # Find user

    user = db.query(User).filter(
        User.username == username
    ).first()


    # Invalid username

    if not user:

        raise HTTPException(
            status_code=401,
            detail="Invalid username or password."
        )


    # Invalid password

    if not verify_password(
        password,
        user.password_hash
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid username or password."
        )


    # Create JWT token

    access_token = create_access_token(
        user.username
    )


    return {

        "success": True,

        "message": "Login successful.",

        "access_token": access_token,

        "token_type": "bearer",

        "username": user.username

    }