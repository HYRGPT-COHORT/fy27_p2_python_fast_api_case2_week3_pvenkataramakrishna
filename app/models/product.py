from sqlalchemy import Integer,String,Float,Numeric,Text,ForeignKey
from sqlalchemy.orm import Mapped,mapped_column,relationship
from app.db.base import Base
from decimal import Decimal

class Product(Base):
    __tablename__="products"
    id:Mapped[int] = mapped_column(Integer,primary_key=True,index=True)
    name:Mapped[str] = mapped_column(String(200),unique=True,index=True,nullable=False)
    description:Mapped[str | None] = mapped_column(Text,nullable=True)
    category_id:Mapped[int] = mapped_column(Integer, ForeignKey("category.id",ondelete="CASCADE"),nullable=False)
    price:Mapped[Decimal] = mapped_column(Numeric(10,2),nullable=False)
    available_quantity:Mapped[int] = mapped_column(Integer,nullable=False,default=0)
    product_url:Mapped[str | None] = mapped_column(String(500),nullable=True)

    category: Mapped["Category"] = relationship("Category",back_populates="products")
