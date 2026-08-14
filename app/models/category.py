from sqlalchemy import Integer,String
from sqlalchemy.orm import Mapped,mapped_column,relationship
from app.db.base import Base

class Category(Base):
    __tablename__ = "category"
    id:Mapped[int] = mapped_column(Integer,primary_key=True,index=True)
    name:Mapped[str] = mapped_column(String(120),unique=True,index=True,nullable=False)

    products :Mapped[list["Product"]] = relationship("Product",back_populates="category")