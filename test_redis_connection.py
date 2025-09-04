#!/usr/bin/env python3
"""
Test Redis connection for Companion project.
"""

import asyncio
import redis.asyncio as redis
from app.config import settings

async def test_redis_connection():
    """Test Redis connection."""
    print("🔍 Testing Redis Connection")
    print("=" * 40)
    
    try:
        # Create Redis connection
        redis_client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            decode_responses=True
        )
        
        # Test connection
        print(f"Connecting to Redis at {settings.REDIS_HOST}:{settings.REDIS_PORT}")
        
        # Ping Redis
        pong = await redis_client.ping()
        print(f"✅ Redis ping successful: {pong}")
        
        # Test basic operations
        await redis_client.set("test_key", "test_value")
        value = await redis_client.get("test_key")
        print(f"✅ Redis set/get test successful: {value}")
        
        # Clean up
        await redis_client.delete("test_key")
        print("✅ Redis cleanup successful")
        
        await redis_client.close()
        print("✅ Redis connection closed successfully")
        
    except redis.ConnectionError as e:
        print(f"❌ Redis connection failed: {e}")
        print("\n💡 To start Redis server:")
        print("   Windows: redis-server")
        print("   Or install Redis via: choco install redis-64")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_redis_connection())
