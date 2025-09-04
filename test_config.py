#!/usr/bin/env python3
"""
Test script to check configuration values
"""

import os
from app.config import settings

def test_config():
    print("🔍 Configuration Test")
    print("=" * 50)
    
    print("\n📋 Environment Variables:")
    print("-" * 30)
    
    # Check required Azure OpenAI variables
    azure_vars = [
        "AZURE_OPENAI_API_KEY_01",
        "AZURE_OPENAI_ENDPOINT_01", 
        "AZURE_OPENAI_DEPLOYMENT_NAME_01",
        "AZURE_OPENAI_API_KEY_02",
        "AZURE_OPENAI_ENDPOINT_02",
        "AZURE_OPENAI_DEPLOYMENT_NAME_02"
    ]
    
    for var in azure_vars:
        value = os.getenv(var)
        if value:
            print(f"✅ {var}: {'*' * 10} (set)")
        else:
            print(f"❌ {var}: NOT SET")
    
    print("\n🔧 Settings from config.py:")
    print("-" * 30)
    
    try:
        print(f"API_KEY: {'*' * 10 if settings.API_KEY else 'NOT SET'}")
        print(f"AZURE_OPENAI_API_KEY_01: {'*' * 10 if settings.AZURE_OPENAI_API_KEY_01 else 'NOT SET'}")
        print(f"AZURE_OPENAI_ENDPOINT_01: {settings.AZURE_OPENAI_ENDPOINT_01 or 'NOT SET'}")
        print(f"AZURE_OPENAI_DEPLOYMENT_NAME_01: {settings.AZURE_OPENAI_DEPLOYMENT_NAME_01 or 'NOT SET'}")
        print(f"AZURE_OPENAI_API_KEY_02: {'*' * 10 if settings.AZURE_OPENAI_API_KEY_02 else 'NOT SET'}")
        print(f"AZURE_OPENAI_ENDPOINT_02: {settings.AZURE_OPENAI_ENDPOINT_02 or 'NOT SET'}")
        print(f"AZURE_OPENAI_DEPLOYMENT_NAME_02: {settings.AZURE_OPENAI_DEPLOYMENT_NAME_02 or 'NOT SET'}")
        print(f"REDIS_HOST: {settings.REDIS_HOST}")
        print(f"REDIS_PORT: {settings.REDIS_PORT}")
        print(f"REDIS_DB: {settings.REDIS_DB}")
        
    except Exception as e:
        print(f"❌ Error loading settings: {e}")
    
    print("\n🎯 Summary:")
    print("-" * 30)
    
    # Check if we have the minimum required config
    has_primary = bool(settings.AZURE_OPENAI_API_KEY_01 and settings.AZURE_OPENAI_ENDPOINT_01 and settings.AZURE_OPENAI_DEPLOYMENT_NAME_01)
    has_secondary = bool(settings.AZURE_OPENAI_API_KEY_02 and settings.AZURE_OPENAI_ENDPOINT_02 and settings.AZURE_OPENAI_DEPLOYMENT_NAME_02)
    
    if has_primary:
        print("✅ Primary Azure OpenAI: CONFIGURED")
    else:
        print("❌ Primary Azure OpenAI: MISSING")
        
    if has_secondary:
        print("✅ Secondary Azure OpenAI: CONFIGURED")
    else:
        print("❌ Secondary Azure OpenAI: MISSING")
        
    if has_primary or has_secondary:
        print("✅ Azure OpenAI: AVAILABLE")
    else:
        print("❌ Azure OpenAI: NOT AVAILABLE")
        print("💡 You need to set up Azure OpenAI environment variables")

if __name__ == "__main__":
    test_config()
