from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from database import get_session
from schemas.user import UserCreate, UserLogin, Token, UserResponse
from models import Users
import crud.user as user_crud
from middleware.exceptions import (
    BillingSoftwareException,
    handle_billing_exception
)
from middleware.auth import get_current_user, get_current_user_id
from middleware.jwt_utils import ACCESS_TOKEN_EXPIRE_MINUTES
import logging
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user_data: UserCreate, session: Session = Depends(get_session)):
    """
    Create a new user with proper exception handling
    """
    try:
        new_user = user_crud.create_user(user_data, session)
        logger.info(f"{new_user.name} user created successfully")
        return new_user
    except BillingSoftwareException as e:
        logger.error(f"Error creating user {user_data.name}: {e}")
        raise handle_billing_exception(e)
    except Exception as e:
        logger.error(f"Error creating user {user_data.name}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Internal server error", "details": str(e)}
        )

@router.post("/login", response_model=Token, status_code=status.HTTP_200_OK)
def login(user_data: UserLogin, session: Session = Depends(get_session)):
    """
    Login user and return JWT token
    """
    try:
        result = user_crud.login_user(user_data, session)
        logger.info(f"User {result['user'].email} logged in successfully")
        return Token(
            access_token=result["access_token"],
            token_type=result["token_type"],
            user_id=result["user"].id,
            expires_in_minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        )
    except BillingSoftwareException as e:
        logger.error(f"Login error for {user_data.email}: {e}")
        raise handle_billing_exception(e)
    except Exception as e:
        logger.error(f"Login error for {user_data.email}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Internal server error", "details": str(e)}
        )

@router.get("/me", response_model=UserResponse, status_code=status.HTTP_200_OK)
def get_current_user_info(current_user: Users = Depends(get_current_user)):
    """
    Get current user information (requires authentication)
    """
    return current_user

@router.get("/{user_id}", response_model=UserResponse, status_code=status.HTTP_200_OK)
def get_user_by_id(user_id: int, session: Session = Depends(get_session)):
    """
    Get user by ID (public endpoint)
    """
    try:
        user = user_crud.get_user_by_id(user_id, session)
        return user
    except BillingSoftwareException as e:
        logger.error(f"Error getting user {user_id}: {e}")
        raise handle_billing_exception(e)
    except Exception as e:
        logger.error(f"Error getting user {user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Internal server error", "details": str(e)}
        )