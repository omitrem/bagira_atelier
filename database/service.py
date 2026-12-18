from sqlalchemy import Boolean, Column, Integer, String
from sqlalchemy.orm import relationship
from .db_sessions import Base


class Service(Base):
    __tablename__ = 'services'

    id = Column(Integer, primary_key=True)
    category = Column(String, nullable=False)
    name = Column(String, nullable=False, unique=True)
    price = Column(Integer, nullable=False)
    is_from_price = Column(Boolean, nullable=False, default=False)
    image = Column(String, nullable=False)

    orders = relationship('Order', back_populates='service')
