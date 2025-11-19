from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, func, ForeignKey
from sqlalchemy.orm import relationship
from .db import Base
from datetime import datetime

class Event(Base):
    __tablename__ = 'events'
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    category = Column(String(50), default='General')
    type = Column(String(50), default='Online')
    location = Column(String(255), default='Online')
    start_time = Column(DateTime)
    end_time = Column(DateTime)
    capacity = Column(Integer, default=100)
    created_at = Column(DateTime, server_default=func.now())
    registrations = relationship('Registration', back_populates='event')

class Registration(Base):
    __tablename__ = 'registrations'
    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey('events.id'))
    name = Column(String(255))
    email = Column(String(255))
    created_at = Column(DateTime, server_default=func.now())
    event = relationship('Event', back_populates='registrations')
