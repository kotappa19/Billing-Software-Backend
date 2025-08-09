
from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from models import Shop
from schemas.shop import ShopCreate, ShopDelete
from middleware.exceptions import (
    NotFoundException, 
    AlreadyExistsException, 
    DatabaseException,
)

def create_shop(shop_data: ShopCreate, session: Session) -> Shop:
    """
    Create a new shop with proper exception handling
    """
    try:
        # Check if shop with same GST number already exists
        existing_shop = session.exec(
            select(Shop).where(Shop.gst_number == shop_data.gst_number)
        ).first()
        
        if existing_shop:
            raise AlreadyExistsException(shop_data.gst_number)
        
        # Check if shop with same phone number already exists
        existing_shop = session.exec(
            select(Shop).where(Shop.phone_number == shop_data.phone_number)
        ).first()
        
        if existing_shop:
            raise AlreadyExistsException(shop_data.phone_number)
        
        # Create new shop
        shop = Shop(
            name=shop_data.name,
            address=shop_data.address,
            gst_number=shop_data.gst_number,
            phone_number=shop_data.phone_number,
            user_id=shop_data.user_id
        )
        
        session.add(shop)
        session.commit()
        session.refresh(shop)
        return shop
        
    except AlreadyExistsException:
        # Re-raise custom exceptions
        raise
    except IntegrityError as e:
        session.rollback()
        if "gst_number" in str(e).lower():
            raise AlreadyExistsException(shop_data.gst_number)
        raise DatabaseException("Integrity constraint violation", e)
    except SQLAlchemyError as e:
        session.rollback()
        raise DatabaseException("Database operation failed", e)
    except Exception as e:
        session.rollback()
        raise DatabaseException("Unexpected error occurred", e)

def get_shop(shop_id: int, session: Session) -> Shop:
    """
    Get a shop by ID with proper exception handling
    """
    try:
        shop = session.exec(select(Shop).where(Shop.id == shop_id, Shop.is_active == True)).first()
        
        if not shop:
            raise NotFoundException(shop_id)
            
        return shop
        
    except NotFoundException:
        # Re-raise custom exceptions
        raise
    except SQLAlchemyError as e:
        raise DatabaseException("Database operation failed", e)
    except Exception as e:
        raise DatabaseException("Unexpected error occurred", e)

def get_all_shops(session: Session, skip: int = 0, limit: int = 100) -> list[Shop]:
    """
    Get all shops with pagination and proper exception handling
    """
    try:
        shops = session.exec(
            select(Shop)
            .where(Shop.is_active == True)
            .offset(skip)
            .limit(limit)
        ).all()
        
        return shops
        
    except SQLAlchemyError as e:
        raise DatabaseException("Database operation failed", e)
    except Exception as e:
        raise DatabaseException("Unexpected error occurred", e)

def get_shops_by_user_id(user_id: int, session: Session, skip: int = 0, limit: int = 100) -> list[Shop]:
    """
    Get all shops owned by a specific user with pagination
    """
    try:
        shops = session.exec(
            select(Shop)
            .where(Shop.user_id == user_id, Shop.is_active == True)
            .offset(skip)
            .limit(limit)
        ).all()
        
        return shops
        
    except SQLAlchemyError as e:
        raise DatabaseException("Database operation failed", e)
    except Exception as e:
        raise DatabaseException("Unexpected error occurred", e)

def update_shop(shop_id: int, shop_data: ShopCreate, session: Session) -> Shop:
    """
    Update a shop with proper exception handling
    """
    try:
        # Check if shop exists
        shop = session.exec(select(Shop).where(Shop.id == shop_id, Shop.is_active == True)).first()
        
        if not shop:
            raise NotFoundException(shop_id)
        
        # Check if GST number is being changed and if new GST number already exists
        if shop_data.gst_number != shop.gst_number:
            existing_shop = session.exec(
                select(Shop).where(Shop.gst_number == shop_data.gst_number)
            ).first()
            
            if existing_shop:
                raise AlreadyExistsException(shop_data.gst_number)

        # Check if phone number is being changed and if new phone number already exists
        if shop_data.phone_number != shop.phone_number:
            existing_shop = session.exec(
                select(Shop).where(Shop.phone_number == shop_data.phone_number)
            ).first()
            
            if existing_shop:
                raise AlreadyExistsException(shop_data.phone_number)
        
        # Update shop data
        shop.name = shop_data.name
        shop.address = shop_data.address
        shop.gst_number = shop_data.gst_number
        shop.phone_number = shop_data.phone_number
        
        session.add(shop)
        session.commit()
        session.refresh(shop)
        return shop
        
    except (NotFoundException, AlreadyExistsException):
        # Re-raise custom exceptions
        raise
    except IntegrityError as e:
        session.rollback()
        if "gst_number" in str(e).lower():
            raise AlreadyExistsException(shop_data.gst_number)
        raise DatabaseException("Integrity constraint violation", e)
    except SQLAlchemyError as e:
        session.rollback()
        raise DatabaseException("Database operation failed", e)
    except Exception as e:
        session.rollback()
        raise DatabaseException("Unexpected error occurred", e)

def delete_shop(shop_id: int, shop_data: ShopDelete, session: Session) -> Shop:
    """
    Soft delete a shop by setting is_active to False
    """
    try:
        shop = session.exec(select(Shop).where(Shop.id == shop_id, Shop.is_active == True)).first()
        
        if not shop:
            raise NotFoundException(shop_id)

        shop.is_active = shop_data.is_active

        session.add(shop)
        session.commit()
        session.refresh(shop)
        return shop

    except NotFoundException:
        # Re-raise custom exceptions
        raise
    except SQLAlchemyError as e:
        session.rollback()
        raise DatabaseException("Database operation failed", e)
    except Exception as e:
        session.rollback()
        raise DatabaseException("Unexpected error occurred", e)