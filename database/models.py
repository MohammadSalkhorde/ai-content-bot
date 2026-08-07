from sqlalchemy import create_engine, Column, Integer, String, Text, Boolean, DateTime, BigInteger, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

# Create base class for all database models
Base = declarative_base()

class User(Base):
    """
    User model representing Telegram users who interact with the bot.
    Stores basic user information and activity tracking.
    """
    __tablename__ = 'users'
    
    # Primary key and unique identifier
    id = Column(Integer, primary_key=True, autoincrement=True)
    chat_id = Column(BigInteger, unique=True, nullable=False, index=True)
    
    # Timestamps for tracking
    registration_date = Column(DateTime, default=datetime.now)
    last_activity = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    is_active = Column(Boolean, default=True)
    
    # Relationships with other tables
    settings = relationship("UserSettings", back_populates="user", uselist=False)
    categories = relationship("ContentCategory", back_populates="user")
    publications = relationship("PublicationHistory", back_populates="user")

class UserSettings(Base):
    """
    UserSettings model storing all configuration for each user.
    Includes content preferences, channel settings, and scheduling options.
    """
    __tablename__ = 'user_settings'
    
    # Primary key and foreign key to User
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, unique=True)
    
    # Content configuration
    category = Column(String(255), nullable=True)
    content_type = Column(String(100), nullable=True)
    
    # Channel configuration
    channel_id = Column(String(255), nullable=True)
    
    # Scheduling configuration
    posts_per_day = Column(Integer, default=1)
    interval_minutes = Column(Integer, default=60)
    is_posting_active = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # Relationship back to User
    user = relationship("User", back_populates="settings")

class ContentCategory(Base):
    """
    ContentCategory model for managing multiple content categories per user.
    Users can have multiple categories and switch between them.
    """
    __tablename__ = 'content_categories'
    
    # Primary key and foreign key to User
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    # Category information
    category_name = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.now)
    
    # Relationship back to User
    user = relationship("User", back_populates="categories")

class PublicationHistory(Base):
    """
    PublicationHistory model for tracking all content published by the bot.
    Stores content, status, and metadata for each publication.
    """
    __tablename__ = 'publication_history'
    
    # Primary key and foreign key to User
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    # Content information
    content_text = Column(Text, nullable=True)
    content_type = Column(String(100), nullable=True)
    channel_id = Column(String(255), nullable=True)
    
    # Publication metadata
    published_at = Column(DateTime, default=datetime.now)
    status = Column(String(50), default='pending')  # pending, success, failed
    
    # Relationship back to User
    user = relationship("User", back_populates="publications")

class ConversationState(Base):
    """
    ConversationState model for managing multi-step conversations.
    Stores current state and temporary data for each user.
    """
    __tablename__ = 'conversation_states'
    
    # Primary key and unique chat_id
    id = Column(Integer, primary_key=True, autoincrement=True)
    chat_id = Column(BigInteger, unique=True, nullable=False, index=True)
    
    # State information
    state = Column(String(50), nullable=True)
    data = Column(Text, nullable=True)  # JSON encoded data
    
    # Timestamp
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

def get_engine():
    """
    Create and return a SQLAlchemy engine instance.
    Uses configuration from the Config class.
    """
    from config.settings import config
    return create_engine(
        config.DATABASE_URL,
        echo=False,
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True
    )

def get_session():
    """
    Create and return a new database session.
    Each call creates a new session with its own connection.
    """
    from config.settings import config
    engine = create_engine(
        config.DATABASE_URL,
        echo=False,
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True
    )
    SessionLocal = sessionmaker(bind=engine)
    return SessionLocal()

def init_db():
    """
    Initialize the database by creating all tables.
    This should be called once when the application starts.
    """
    from config.settings import config
    engine = create_engine(
        config.DATABASE_URL,
        echo=False,
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True
    )
    Base.metadata.create_all(engine)