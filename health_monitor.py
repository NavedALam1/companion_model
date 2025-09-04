#!/usr/bin/env python3
"""
Health Monitoring Script for Companion
Checks the health of Azure OpenAI deployments and updates status.
Can be run manually or scheduled with cron.
"""

import asyncio
import logging
import sys
import time
from pathlib import Path

# Add the app directory to the Python path
sys.path.append(str(Path(__file__).parent / "app"))

from app.tasks import update_health_status, get_health_status
from app.config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main function to run health monitoring."""
    logger.info("Starting Companion Health Monitoring...")
    
    try:
        # Update health status
        logger.info("Checking health of Azure OpenAI deployments...")
        health_status = update_health_status()
        
        # Log the results
        logger.info(f"Health check completed:")
        logger.info(f"  Primary LLM: {health_status.get('primary_llm', 'unknown')}")
        logger.info(f"  Secondary LLM: {health_status.get('secondary_llm', 'unknown')}")
        
        # Check if any deployment is unhealthy
        unhealthy_count = sum(1 for status in health_status.values() if status == "unhealthy")
        
        if unhealthy_count > 0:
            logger.warning(f"Found {unhealthy_count} unhealthy deployment(s)")
            return 1  # Exit with error code
        else:
            logger.info("All deployments are healthy!")
            return 0  # Exit successfully
            
    except Exception as e:
        logger.error(f"Error during health monitoring: {str(e)}")
        return 1  # Exit with error code


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code) 