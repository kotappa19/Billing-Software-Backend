from fastapi import APIRouter, Depends
from sqlmodel import Session
from database import get_session
from schemas.shop import ShopCreate
import crud.shop as shop_crud

router = APIRouter(prefix="/shops", tags=["shops"])

@router.post("/")
def create_shop(shop_data: ShopCreate, session: Session = Depends(get_session)):
    return shop_crud.create_shop(shop_data, session)