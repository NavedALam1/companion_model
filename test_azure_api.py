import openai
import sys
import os

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.config import settings

def test_azure_api():
    """Test Azure OpenAI API directly"""
    print("Testing Azure OpenAI API...")
    print("=" * 50)
    
    # Configure Azure OpenAI
    openai.api_type = "azure"
    openai.api_key = settings.AZURE_OPENAI_API_KEY
    openai.api_base = settings.AZURE_OPENAI_ENDPOINT
    openai.api_version = "2023-05-15"
    
    print(f"API Key: {settings.AZURE_OPENAI_API_KEY[:10]}...")
    print(f"Endpoint: {settings.AZURE_OPENAI_ENDPOINT}")
    print(f"Deployment: {settings.AZURE_OPENAI_DEPLOYMENT_NAME}")
    
    try:
        # Simple test
        response = openai.ChatCompletion.create(
            engine=settings.AZURE_OPENAI_DEPLOYMENT_NAME,  # Use 'engine' for Azure
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Say hello in Hinglish"}
            ],
            max_tokens=50,
            temperature=0.7
        )
        
        result = response.choices[0].message.content.strip()
        print(f"API Response: {result}")
        print("✅ Azure OpenAI API is working!")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print(f"Error type: {type(e)}")

if __name__ == "__main__":
    test_azure_api() 