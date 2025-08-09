from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from typing import List
from database import get_session
from schemas.shop import ShopCreate, ShopDelete
from models import Shop, Users
import crud.shop as shop_crud
from middleware.exceptions import (
    BillingSoftwareException,
    handle_billing_exception
)
from middleware.auth import get_current_user, get_current_user_id
import logging
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/shops", tags=["shops"])

@router.post("/", response_model=Shop, status_code=status.HTTP_201_CREATED)
def create_shop(
    shop_data: ShopCreate, 
    session: Session = Depends(get_session),
    current_user: Users = Depends(get_current_user)
):
    """
    Create a new shop with proper exception handling (requires authentication)
    """
    try:
        # Set the user_id from the authenticated user
        shop_data.user_id = current_user.id
        new_shop = shop_crud.create_shop(shop_data, session)
        logger.info(f"{new_shop.name} shop created successfully by user {current_user.id}")
        return new_shop
    except BillingSoftwareException as e:
        logger.error(f"Error creating shop {shop_data.name}: {e}")
        raise handle_billing_exception(e)
    except Exception as e:
        logger.error(f"Error creating shop {shop_data.name}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Internal server error", "details": str(e)}
        )

@router.get("/{shop_id}", response_model=Shop)
def get_shop(shop_id: int, session: Session = Depends(get_session)):
    """
    Get a shop by ID with proper exception handling (public endpoint)
    """
    try:
        shop = shop_crud.get_shop(shop_id, session)
        logger.info(f"{shop.name} shop fetched successfully")
        return shop
    except BillingSoftwareException as e:
        logger.error(f"Error fetching shop {shop_id}: {e}")
        raise handle_billing_exception(e)
    except Exception as e:
        logger.error(f"Error fetching shop {shop_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Internal server error", "details": str(e)}
        )

@router.get("/", response_model=List[Shop])
def get_all_shops(
    skip: int = 0, 
    limit: int = 100, 
    session: Session = Depends(get_session)
):
    """
    Get all shops with pagination and proper exception handling (public endpoint)
    """
    try:
        shops = shop_crud.get_all_shops(session, skip=skip, limit=limit)
        logger.info(f"{len(shops)} shops fetched successfully")
        return shops
    except BillingSoftwareException as e:
        logger.error(f"Error fetching shops: {e}")
        raise handle_billing_exception(e)
    except Exception as e:
        logger.error(f"Error fetching shops: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Internal server error", "details": str(e)}
        )

@router.get("/my-shops/", response_model=List[Shop])
def get_my_shops(
    skip: int = 0, 
    limit: int = 100, 
    session: Session = Depends(get_session),
    current_user: Users = Depends(get_current_user)
):
    """
    Get all shops owned by the current user (requires authentication)
    """
    try:
        shops = shop_crud.get_shops_by_user_id(current_user.id, session, skip=skip, limit=limit)
        logger.info(f"{len(shops)} shops fetched for user {current_user.id}")
        return shops
    except BillingSoftwareException as e:
        logger.error(f"Error fetching shops for user {current_user.id}: {e}")
        raise handle_billing_exception(e)
    except Exception as e:
        logger.error(f"Error fetching shops for user {current_user.id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Internal server error", "details": str(e)}
        )

@router.put("/{shop_id}", response_model=Shop)
def update_shop(
    shop_id: int, 
    shop_data: ShopCreate, 
    session: Session = Depends(get_session),
    current_user: Users = Depends(get_current_user)
):
    """
    Update a shop with proper exception handling (requires authentication and ownership)
    """
    try:
        # Verify shop ownership
        existing_shop = shop_crud.get_shop(shop_id, session)
        if existing_shop.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only update your own shops"
            )
        
        updated_shop = shop_crud.update_shop(shop_id, shop_data, session)
        logger.info(f"{updated_shop.name} shop updated successfully by user {current_user.id}")
        return updated_shop
    except BillingSoftwareException as e:
        logger.error(f"Error updating shop {shop_id}: {e}")
        raise handle_billing_exception(e)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating shop {shop_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Internal server error", "details": str(e)}
        )

@router.put("/{shop_id}/deactivate", response_model=Shop)
def deactivate_shop(
    shop_id: int, 
    shop_data: ShopDelete, 
    session: Session = Depends(get_session),
    current_user: Users = Depends(get_current_user)
):
    """
    Soft delete a shop by deactivating it (requires authentication and ownership)
    """
    try:
        # Verify shop ownership
        existing_shop = shop_crud.get_shop(shop_id, session)
        if existing_shop.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only deactivate your own shops"
            )
        
        deleted_shop = shop_crud.delete_shop(shop_id, shop_data, session)
        logger.info(f"{deleted_shop.name} shop deleted successfully by user {current_user.id}")
        return deleted_shop
    except BillingSoftwareException as e:
        logger.error(f"Error deleting shop {shop_id}: {e}")
        raise handle_billing_exception(e)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting shop {shop_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Internal server error", "details": str(e)}
        )
