from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# Import all models so they are registered on Base before create_all().
from app.models.user import User          
from app.models.category import Category   
from app.models.product import Product      
from app.models.cart import CartItem        
from app.models.order import Order, OrderDetail  