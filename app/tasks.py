import logging
import asyncio
import aiohttp
import json
import redis
from app.dependencies import primary_azureoai_llm_conf, secondary_azureoai_llm_conf, settings_dependency
from app.config import global_azureoai_llm_health_status

logger = logging.getLogger(__name__)

# Redis client for health status storage
redis_client = redis.Redis(
    host=settings_dependency.REDIS_HOST,
    port=settings_dependency.REDIS_PORT,
    db=settings_dependency.REDIS_DB,
    decode_responses=True
)


def check_health_of_region_sync(deployment_config):
    """Wrapper to run the async health check in a sync task."""
    return asyncio.run(check_health_of_region(deployment_config))


async def send_health_check_message(deployment_config):
    """Send a simple 'hi' message to check the health of the deployment."""
    url = f"{deployment_config['api_base']}/openai/deployments/{deployment_config['deployment_name']}/chat/completions?api-version=2023-12-01-preview"
    headers = {"api-key": deployment_config["api_key"]}

    payload = {
        "messages": [{"role": "user", "content": "hi"}],
        "temperature": 0.7,
        "max_tokens": 50,
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, json=payload) as response:
                if response.status == 200:
                    return True  # successful response
                else:
                    logger.warning(f"Failed health check for {deployment_config['deployment_name']} - Status: {response.status}")
                    return False  # failed response
    except Exception as e:
        logger.error(f"Error sending health check message for {deployment_config['deployment_name']}: {e}")
        return False  # error occurred


async def check_health_of_region(deployment_config, retries=5, failure_threshold=2):
    """Check the health of a specific Azure region by sending 'hi' messages and counting failures."""
    failure_count = 0

    for _ in range(retries):
        is_healthy = await send_health_check_message(deployment_config)
        if not is_healthy:
            failure_count += 1
        
        if failure_count >= failure_threshold:
            logger.error(f"{deployment_config['deployment_name']} is marked as unhealthy after {failure_count} failed attempts.")
            return False  # Mark as unhealthy if failures exceed threshold

        await asyncio.sleep(1)  # Optional: wait a second before next retry

    logger.info(f"{deployment_config['deployment_name']} is healthy with {failure_count} failures.")
    return True


def update_health_status():
    """Task to periodically check the health of primary and secondary regions."""
    global global_azureoai_llm_health_status

    # Log the start of the health check
    logger.info("Checking health status for primary and secondary Azure regions...")

    # Check the primary deployment health using sync wrapper
    primary_health = check_health_of_region_sync(primary_azureoai_llm_conf["deployment_openai"])

    # Check the secondary deployment health using sync wrapper
    secondary_health = check_health_of_region_sync(secondary_azureoai_llm_conf["deployment_openai"])

    # Update global health status
    global_azureoai_llm_health_status = {
        "primary_llm": "healthy" if primary_health else "unhealthy",
        "secondary_llm": "healthy" if secondary_health else "unhealthy"
    }

    # Store in Redis for persistence
    redis_client.set("global_llm_health_status", json.dumps(global_azureoai_llm_health_status))
    
    logger.info(f"Health status updated: {global_azureoai_llm_health_status}")
    return global_azureoai_llm_health_status


def get_health_status():
    """Get the current health status from Redis or global variable."""
    try:
        # Try to get from Redis first
        status = redis_client.get("global_llm_health_status")
        if status:
            return json.loads(status)
    except Exception as e:
        logger.error(f"Error getting health status from Redis: {e}")
    
    # Fallback to global variable
    return global_azureoai_llm_health_status


def get_healthy_deployment_config():
    """Get the configuration for a healthy deployment, preferring primary over secondary."""
    health_status = get_health_status()
    
    # Check primary first
    if health_status.get("primary_llm") == "healthy":
        logger.info("Using primary Azure OpenAI deployment")
        return primary_azureoai_llm_conf["deployment_openai"]
    
    # Fallback to secondary
    elif health_status.get("secondary_llm") == "healthy":
        logger.info("Using secondary Azure OpenAI deployment")
        return secondary_azureoai_llm_conf["deployment_openai"]
    
    # If both are unhealthy, use primary as default
    else:
        logger.warning("Both deployments are unhealthy, using primary as default")
        return primary_azureoai_llm_conf["deployment_openai"] 