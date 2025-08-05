from sqlmodel import Session
from models import Shop
from schemas.shop import ShopCreate

def create_shop(shop_data: ShopCreate, session: Session) -> Shop:
    shop = Shop.from_orm(shop_data)
    session.add(shop)
    session.commit()
    session.refresh(shop)
    return shop
