from sqlalchemy import Integer,ForeignKey
from sqlalchemy.orm import Mapped,mapped_column,relationship
from app.db.base import Base

class CartItem(Base):
    __tablename__ = "carts"
    id:Mapped[int] = mapped_column(Integer,primary_key=True,index=True)
    user_id:Mapped[int] = mapped_column(Integer,ForeignKey("users.id",ondelete="CASCADE"),nullable=False)
    product_id:Mapped[int] = mapped_column(Integer,ForeignKey("products.id",ondelete="CASCADE"),nullable=False)
    quantity:Mapped[int] = mapped_column(Integer,nullable=False)

    user: Mapped["User"] = relationship("User",back_populates="cart_items")
    product: Mapped["Product"] = relationship("Product")