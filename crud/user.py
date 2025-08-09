from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from models import Users
from schemas.user import UserCreate, UserLogin
from middleware.exceptions import (
    AlreadyExistsException, 
    DatabaseException,
    NotFoundException,
    UnauthorizedException,
)
from passlib.context import CryptContext
from middleware.jwt_utils import create_user_token
import logging

logger = logging.getLogger(__name__)

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)

def create_user(user_data: UserCreate, session: Session) -> Users:
    """
    Create a new user with proper exception handling and password hashing
    """
    try:
        # Check if user with same email already exists
        existing_user = session.exec(
            select(Users).where(Users.email == user_data.email)
        ).first()
        
        if existing_user:
            raise AlreadyExistsException(user_data.email)
        
        # Check if user with same phone number already exists
        existing_user = session.exec(
            select(Users).where(Users.phone_number == user_data.phone_number)
        ).first()
        
        if existing_user:
            raise AlreadyExistsException(user_data.phone_number)
        
        # Hash the password
        hashed_password = get_password_hash(user_data.password)
        
        # Create new user
        user = Users(
            name=user_data.name,
            email=user_data.email,
            password=hashed_password,
            phone_number=user_data.phone_number
        )

        session.add(user)
        session.commit()
        session.refresh(user)
        return user
    
    except AlreadyExistsException:
        # Re-raise custom exceptions
        raise
    except IntegrityError as e:
        session.rollback()
        if "email" in str(e).lower():
            raise AlreadyExistsException(user_data.email)
        if "phone_number" in str(e).lower():
            raise AlreadyExistsException(user_data.phone_number)
        raise DatabaseException("Integrity constraint violation", e)
    except SQLAlchemyError as e:
        session.rollback()
        raise DatabaseException("Database operation failed", e)
    except Exception as e:
        session.rollback()
        raise DatabaseException("Unexpected error occurred", e)

def authenticate_user(email: str, password: str, session: Session) -> Users:
    """
    Authenticate a user with email and password
    """
    try:
        user = session.exec(select(Users).where(Users.email == email)).first()
        
        if not user:
            return None
        
        if not verify_password(password, user.password):
            return None
        
        return user
    
    except SQLAlchemyError as e:
        logger.error(f"Database error during authentication: {e}")
        raise DatabaseException("Database operation failed", e)
    except Exception as e:
        logger.error(f"Unexpected error during authentication: {e}")
        raise DatabaseException("Unexpected error occurred", e)

def login_user(user_data: UserLogin, session: Session) -> dict:
    """
    Login a user and return user data with JWT token
    """
    try:
        user = authenticate_user(user_data.email, user_data.password, session)
        
        if not user:
            raise UnauthorizedException("Invalid email or password")
        
        if not user.is_active:
            raise UnauthorizedException("User account is deactivated")
        
        # Generate JWT token
        token = create_user_token(user.id)
        
        return {
            "user": user,
            "access_token": token,
            "token_type": "bearer"
        }
    
    except UnauthorizedException:
        # Re-raise custom exceptions
        raise
    except SQLAlchemyError as e:
        session.rollback()
        raise DatabaseException("Database operation failed", e)
    except Exception as e:
        session.rollback()
        raise DatabaseException("Unexpected error occurred", e)

def get_user_by_id(user_id: int, session: Session) -> Users:
    """
    Get a user by ID
    """
    try:
        user = session.exec(select(Users).where(Users.id == user_id)).first()
        
        if not user:
            raise NotFoundException(f"User with ID {user_id}")
        
        return user
    
    except NotFoundException:
        raise
    except SQLAlchemyError as e:
        raise DatabaseException("Database operation failed", e)
    except Exception as e:
        raise DatabaseException("Unexpected error occurred", e)

def get_user_by_email(email: str, session: Session) -> Users:
    """
    Get a user by email
    """
    try:
        user = session.exec(select(Users).where(Users.email == email)).first()
        
        if not user:
            raise NotFoundException(f"User with email {email}")
        
        return user
    
    except NotFoundException:
        raise
    except SQLAlchemyError as e:
        raise DatabaseException("Database operation failed", e)
    except Exception as e:
        raise DatabaseException("Unexpected error occurred", e)