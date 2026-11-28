# Current release (SQLAlchemy). Column list is generated from the model.
from sqlalchemy import BigInteger, Column, DateTime, Text
from .base import Base

class Order(Base):
    __tablename__ = "orders"
    id = Column(BigInteger, primary_key=True)
    customer_id = Column(BigInteger, nullable=False)
    total_minor = Column(BigInteger, nullable=False)
    shipping_notes = Column(Text)
    created_at = Column(DateTime(timezone=True))
