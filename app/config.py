import os
from typing import Optional
from pydantic import BaseSettings


class Settings(BaseSettings):
    # API Configuration
    API_KEY: str
    """API key for the application. This is used to authenticate the API calls."""
    DEBUG: bool = False
    
    # OpenAI Configuration
    # OPENAI_API_KEY: str = "your-openai-api-key-here"  # Add your OpenAI API key here
    
    # Azure OpenAI Configuration - Primary Region (Region 01)
    AZURE_OPENAI_API_KEY_01: str
    AZURE_OPENAI_ENDPOINT_01: str
    AZURE_OPENAI_DEPLOYMENT_NAME_01: str
    
    # Azure OpenAI Configuration - Secondary Region (Region 02) - Backup
    AZURE_OPENAI_API_KEY_02: str = "your-secondary-azure-api-key"
    AZURE_OPENAI_ENDPOINT_02: str = "https://your-secondary-region.openai.azure.com/"
    AZURE_OPENAI_DEPLOYMENT_NAME_02: str = "gpt4omini-backup"
    
    # Redis Configuration
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    
    # AWS Configuration (for logging)
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_CLOUD_WATCH_METRIC_NAMESPACE: str = "Companion/StatsMiddleware"
    AWS_CLOUD_WATCH_LOG_GROUP: str = "CompanionLogs"
    AWS_CLOUD_WATCH_LOG_STREAM: str = "logs"
    
    # Companion-specific settings
    COMPANION_NAME: str = "Companion"
    MOOD_TRACKING_ENABLED: bool = True
    

    
    # Health Monitoring Configuration
    HEALTH_CHECK_INTERVAL_MINUTES: int = 5
    HEALTH_CHECK_RETRIES: int = 5
    HEALTH_CHECK_FAILURE_THRESHOLD: int = 2
    
    class Config:
        env_file = ".env"


settings = Settings()
# Global health status for Azure OpenAI LLM services
global_azureoai_llm_health_status = {
    "primary_llm": "healthy",
    "secondary_llm": "healthy"
}

