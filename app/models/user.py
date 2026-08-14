from sqlalchemy import Integer,String
from sqlalchemy.orm import Mapped,mapped_column,relationship
from app.db.base import Base

class User(Base):
    __tablename__ = "users"
    id:Mapped[int] = mapped_column(Integer,primary_key=True,index=True)
    name:Mapped[str] = mapped_column(String(120),nullable=False)
    email:Mapped[str] = mapped_column(String(255), unique=True,index=True,nullable=False)
    hashed_password:Mapped[str] =mapped_column(String(255),nullable=False)
    mobile:Mapped[str] = mapped_column(String(15),nullable=False)
    role:Mapped[str]=mapped_column(String(20),nullable=False,default="customer")

    cart_items:Mapped[list["CartItem"]] = relationship("CartItem", back_populates="user",cascade="all , delete-orphan",passive_deletes=True)
    orders:Mapped[list["Order"]] = relationship("Order", back_populates="user", cascade="all, delete-orphan",passive_deletes=True)