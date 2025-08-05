from pydantic import BaseModel

class ShopCreate(BaseModel):
    name: str
    address: str
    gst_number: str
    phone_number: str
