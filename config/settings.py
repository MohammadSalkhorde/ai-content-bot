import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """
    Configuration class for the Telegram Content Bot.
    All settings are loaded from environment variables.
    """
    
    # Telegram Bot Configuration
    BOT_TOKEN = os.getenv('BOT_TOKEN')
    REQUIRED_CHANNEL = os.getenv('REQUIRED_CHANNEL', '')
    
    # Database Configuration
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    DB_NAME = os.getenv('DB_NAME', 'telegram_bot_db')
    
    # AI Service Configuration - Google Gemini
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    AI_SERVICE = os.getenv('AI_SERVICE', 'gemini')
    
    # Application Configuration
    TIMEZONE = os.getenv('TIMEZONE', 'Asia/Tehran')
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    @property
    def DATABASE_URL(self):
        """
        Generate database connection URL for SQLAlchemy.
        Returns a MySQL connection string with pymysql driver.
        """
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}/{self.DB_NAME}?charset=utf8mb4"

# Create a singleton instance of Config
config = Config()