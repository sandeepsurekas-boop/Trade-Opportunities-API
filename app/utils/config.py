import os
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()

class Config:
    """Configuration settings for the application"""
    
    # API settings
    API_TITLE = "Trade Opportunities API"
    API_DESCRIPTION = "API for analyzing market data and providing trade opportunities for specific sectors in India"
    API_VERSION = "1.0.0"
    
    # Security settings
    SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-replace-in-production")
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 30
    
    # Rate limiting
    RATE_LIMIT = int(os.getenv("RATE_LIMIT", "60"))  # requests per minute
    RATE_LIMIT_WINDOW = 60  # seconds
    
    # External APIs
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "your-api-key-here")
    
    # Cache settings
    CACHE_EXPIRY = int(os.getenv("CACHE_EXPIRY", "3600"))  # seconds