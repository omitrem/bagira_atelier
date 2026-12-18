from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from .db_sessions import Base


class Order(Base):
    __tablename__ = 'orders'

    id = Column(Integer, primary_key=True)
    order_date = Column(String, nullable=False)
    source = Column(String, nullable=False)
    needs_site = Column(String, nullable=False)
    service_id = Column(Integer, ForeignKey('services.id'), nullable=False)
    amount = Column(Integer, nullable=False)

    service = relationship('Service', back_populates='orders')
