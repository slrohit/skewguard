# Proposed release.
from sqlalchemy import BigInteger, Column, DateTime
from .base import Base

class Order(Base):
    __tablename__ = "orders"
    id = Column(BigInteger, primary_key=True)
    customer_id = Column(BigInteger, nullable=False)
    total_minor = Column(BigInteger, nullable=False)
    created_at = Column(DateTime(timezone=True))
