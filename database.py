"""
Database models for AD.CONNECT NETWORK Bot
SQLite with SQLAlchemy ORM
"""

from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from config import DATABASE_URL

Base = declarative_base()
engine = create_engine(DATABASE_URL, echo=False)
Session = sessionmaker(bind=engine)

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    phone_number = Column(String, unique=True, nullable=False)
    name = Column(String)
    role = Column(String, default='user')  # user, seller, moderator, admin
    join_date = Column(DateTime, default=datetime.utcnow)
    sales_count = Column(Integer, default=0)
    rating = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)
    last_activity = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

class Product(Base):
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    title = Column(String, nullable=False)
    description = Column(Text)
    price = Column(Float, nullable=False)
    category = Column(String)
    image_hash = Column(String)  # For duplicate detection
    contact_phone = Column(String)
    location = Column(String)
    group_name = Column(String)
    posted_at = Column(DateTime, default=datetime.utcnow)
    is_flagged = Column(Boolean, default=False)
    auto_repost_enabled = Column(Boolean, default=False)

class ScamReport(Base):
    __tablename__ = 'scam_reports'
    
    id = Column(Integer, primary_key=True)
    reporter_id = Column(Integer, ForeignKey('users.id'))
    reported_user_phone = Column(String)
    amount_lost = Column(Float)
    product_name = Column(String)
    group_name = Column(String)
    incident_date = Column(DateTime)
    description = Column(Text)
    status = Column(String, default='open')  # open, investigating, resolved
    created_at = Column(DateTime, default=datetime.utcnow)

class SecurityAlert(Base):
    __tablename__ = 'security_alerts'
    
    id = Column(Integer, primary_key=True)
    alert_type = Column(String)  # emergency, suspicious_link, duplicate_product, scam
    user_phone = Column(String)
    message_content = Column(Text)
    action_taken = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

class DuplicateProduct(Base):
    __tablename__ = 'duplicate_products'
    
    id = Column(Integer, primary_key=True)
    product_id_1 = Column(Integer, ForeignKey('products.id'))
    product_id_2 = Column(Integer, ForeignKey('products.id'))
    price_difference_percent = Column(Float)
    flagged_at = Column(DateTime, default=datetime.utcnow)
    resolved = Column(Boolean, default=False)

class GroupMessage(Base):
    __tablename__ = 'group_messages'
    
    id = Column(Integer, primary_key=True)
    group_name = Column(String)
    sender_phone = Column(String)
    message_content = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

class AutoRepost(Base):
    __tablename__ = 'auto_reposts'
    
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id'))
    target_groups = Column(String)  # Comma-separated group names
    repost_frequency = Column(String, default='weekly')
    next_repost_date = Column(DateTime)
    times_reposted = Column(Integer, default=0)
    enabled = Column(Boolean, default=True)

# Create tables
Base.metadata.create_all(engine)

def get_session():
    return Session()
