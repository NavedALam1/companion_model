from functools import lru_cache
from typing import Callable, Optional
import logging

import redis.asyncio as Redis
from fastapi import HTTPException, Request

from .config import settings

REDIS_TYPE = type(Redis)
logger = logging.getLogger(__name__)


@lru_cache
def get_settings():
    """Get settings from config.py.

    This is cached so that the settings are not loaded again and again.
    """
    return settings


# settings as a dependency for the fastapi app
# settings are cached so that the settings are not loaded again and again.
settings_dependency = get_settings()


class RedisDependency:
    """FastAPI Dependency for Redis Connections."""

    redis: Optional[REDIS_TYPE] = None

    async def __call__(self) -> REDIS_TYPE:
        if self.redis is None:
            await self.init()
        return self.redis

    async def init(self) -> None:
        """Initialises the Redis Dependency."""
        connection_pool = Redis.ConnectionPool(
            host=settings_dependency.REDIS_HOST, 
            port=settings_dependency.REDIS_PORT, 
            db=settings_dependency.REDIS_DB
        )
        self.redis = await Redis.Redis(connection_pool=connection_pool, auto_close_connection_pool=False)


# redis as a dependency for the fastapi app
# this is cached so that the redis connection is not created again and again
redis_dependency: RedisDependency = RedisDependency()


def verify_token(req: Request):
    """Verify the API key.

    Args:
        req (Request): The request object.

    Raises:
        HTTPException: If the API key is invalid.
    """
    token = req.headers.get("Authorization", None)
    
    if token == settings_dependency.API_KEY:
        return True
    raise HTTPException(status_code=401, detail="Unauthorized")


token_dependency: Callable = verify_token


# Azure OpenAI Configuration for Primary Region (Region 01)
primary_azureoai_llm_conf = {
    "deployment_openai": {
        "api_key": settings_dependency.AZURE_OPENAI_API_KEY_01,
        "api_base": settings_dependency.AZURE_OPENAI_ENDPOINT_01,
        "deployment_name": settings_dependency.AZURE_OPENAI_DEPLOYMENT_NAME_01,
    }
}

# Azure OpenAI Configuration for Secondary Region (Region 02) - Backup
secondary_azureoai_llm_conf = {
    "deployment_openai": {
        "api_key": settings_dependency.AZURE_OPENAI_API_KEY_02,
        "api_base": settings_dependency.AZURE_OPENAI_ENDPOINT_02,
        "deployment_name": settings_dependency.AZURE_OPENAI_DEPLOYMENT_NAME_02,
    }
} 