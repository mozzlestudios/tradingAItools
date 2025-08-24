from pydantic_settings import BaseSettings
import os
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

class Settings(BaseSettings):
    """
    Settings class to manage configuration using environment variables.
    The API keys and secrets are stored in an environment file for security.
    """
    api_key: str
    api_secret: str
    access_token: str = None  # This will be set after the user logs in and generates a session.

    class Config:
        env_file = "creds.env"  # Specifies the environment file where sensitive data is stored.
        env_file_encoding = 'utf-8'  # Ensure the file is read with the correct encoding.
# Create a settings instance to be used throughout the application.
settings = Settings()
