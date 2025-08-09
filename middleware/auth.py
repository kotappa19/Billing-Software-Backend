from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from middleware.jwt_utils import verify_token
from database import get_session
from sqlmodel import Session, select
from models import Users

# Security scheme for JWT Bearer token
security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session)
) -> Users:
    """
    Dependency function to get the current authenticated user
    
    Args:
        credentials: JWT Bearer token from request header
        session: Database session
    
    Returns:
        User: The authenticated user object
    
    Raises:
        HTTPException: If token is invalid or user not found
    """
    token = credentials.credentials
    user_id = verify_token(token)
    
    # Get user from database
    statement = select(Users).where(Users.id == user_id)
    user = session.exec(statement).first()
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    return user

def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> int:
    """
    Dependency function to get just the current user ID from JWT token
    
    Args:
        credentials: JWT Bearer token from request header
    
    Returns:
        int: The authenticated user ID
    
    Raises:
        HTTPException: If token is invalid
    """
    token = credentials.credentials
    user_id = verify_token(token)
    return user_id

def get_optional_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    session: Session = Depends(get_session)
) -> Optional[Users]:
    """
    Optional dependency function to get current user (returns None if no token)
    
    Args:
        credentials: Optional JWT Bearer token from request header
        session: Database session
    
    Returns:
        Optional[User]: The authenticated user object or None
    """
    if credentials is None:
        return None
    
    try:
        token = credentials.credentials
        user_id = verify_token(token)
        
        # Get user from database
        statement = select(Users).where(Users.id == user_id)
        user = session.exec(statement).first()
        
        if user is None or not user.is_active:
            return None
        
        return user
    except HTTPException:
        return None
