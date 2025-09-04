# Companion - Emotional Support AI

A compassionate AI-powered emotional support companion built with FastAPI, designed to provide empathetic listening, mood tracking, and crisis detection.

## 🌟 Features

### **Core Functionality**
- **Emotional Support Chat**: AI-powered conversations with empathy and understanding
- **Mood Tracking**: Automatic mood detection and manual mood logging
- **Crisis Detection**: Real-time crisis indicator detection with appropriate resources
- **Session Management**: Persistent conversation context and user sessions
- **Mood Insights**: AI-generated insights about emotional patterns

### **Safety & Support**
- **Crisis Resources**: Automatic provision of crisis hotlines and resources
- **Privacy Protection**: Secure handling of sensitive emotional data
- **Professional Boundaries**: Clear distinction between support and professional therapy
- **Crisis Logging**: Secure logging of crisis events for intervention

### **Technical Features**
- **FastAPI Backend**: Modern, async Python web framework
- **Azure OpenAI Integration**: Advanced AI for empathetic responses (with fallback to OpenAI)
- **Redis Caching**: Session management and data caching
- **Comprehensive Logging**: Detailed logging for monitoring and debugging
- **Rate Limiting**: Protection against abuse
- **Input Validation**: Security and safety validation
- **Health Monitoring**: Azure OpenAI deployment health checks with automatic failover

## 🚀 Quick Start

### **Prerequisites**
- Python 3.8+
- Redis server
- Azure OpenAI API key and endpoint (or OpenAI API key)

### **Installation**

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Companion
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   Create a `.env` file:
   ```env
   # API Authentication (REQUIRED for production)
   API_KEY=Token your_secure_api_key_here
   
   # Azure OpenAI Configuration (Recommended)
   AZURE_OPENAI_API_KEY_01=your_primary_azure_api_key
   AZURE_OPENAI_ENDPOINT_01=https://your-primary-region.openai.azure.com/
   AZURE_OPENAI_DEPLOYMENT_NAME_01=gpt4omini
   
   # Azure OpenAI Configuration - Secondary Region (Backup)
   AZURE_OPENAI_API_KEY_02=your_secondary_azure_api_key
   AZURE_OPENAI_ENDPOINT_02=https://your-secondary-region.openai.azure.com/
   AZURE_OPENAI_DEPLOYMENT_NAME_02=gpt4omini-backup
   
   # OpenAI Configuration (Fallback)
   OPENAI_API_KEY=your_openai_api_key_here
   
   # Redis Configuration
   REDIS_HOST=localhost
   REDIS_PORT=6379
   REDIS_DB=0
   
   # AWS Configuration (for logging)
   AWS_ACCESS_KEY_ID=your_aws_access_key
   AWS_SECRET_ACCESS_KEY=your_aws_secret_key
   AWS_CLOUD_WATCH_METRIC_NAMESPACE=Companion/StatsMiddleware
   AWS_CLOUD_WATCH_LOG_GROUP=CompanionLogs
   AWS_CLOUD_WATCH_LOG_STREAM=logs
   ```

4. **Start the application**
   ```bash
   python start_frontend.py
   ```

5. **Access the application**
   - Frontend: http://localhost:8001
   - API Documentation: http://localhost:8001/docs
   - Health Check: http://localhost:8001/api/v1/health/status

## 🔒 Production Security

### **API Key Security**
- **Never commit API keys** to version control
- **Use environment variables** for all sensitive configuration
- **Rotate API keys** regularly
- **Use strong, unique API keys** for production

### **Environment Setup**
```bash
# Production environment setup
export API_KEY="Token your-secure-production-key"
export AZURE_OPENAI_API_KEY_01="your-azure-key"
export AZURE_OPENAI_ENDPOINT_01="https://your-endpoint.openai.azure.com/"
```

### **Health Monitoring**
```bash
# Run health monitoring (every 5 minutes)
*/5 * * * * cd /path/to/Companion && python health_monitor.py
```

## 📚 API Endpoints

### **Chat & Support**
- `POST /api/v1/chat` - Main emotional support chat endpoint
- `POST /api/v1/mood/track` - Track user mood and get insights
- `POST /api/v1/crisis/detect` - Analyze message for crisis indicators

### **User Management**
- `GET /api/v1/user/{user_id}/profile` - Get user profile
- `GET /api/v1/user/{user_id}/mood/history` - Get mood history

### **Resources**
- `GET /api/v1/resources/crisis` - Get crisis resources and hotlines

### **Health Monitoring**
- `GET /api/v1/health/status` - Get Azure OpenAI deployment health status
- `POST /api/v1/health/update` - Manually trigger health status update

## 🔧 Configuration

### **Environment Variables**

#### **Required for Production**
- `API_KEY`: Your secure API key for authentication (REQUIRED)

#### **Azure OpenAI (Recommended)**
- `AZURE_OPENAI_API_KEY_01`: Primary Azure OpenAI API key
- `AZURE_OPENAI_ENDPOINT_01`: Primary Azure OpenAI endpoint URL
- `AZURE_OPENAI_DEPLOYMENT_NAME_01`: Primary deployment name
- `AZURE_OPENAI_API_KEY_02`: Secondary Azure OpenAI API key (backup)
- `AZURE_OPENAI_ENDPOINT_02`: Secondary Azure OpenAI endpoint URL
- `AZURE_OPENAI_DEPLOYMENT_NAME_02`: Secondary deployment name

#### **OpenAI (Fallback)**
- `OPENAI_API_KEY`: Your OpenAI API key (used if Azure OpenAI is not configured)

#### **Redis Configuration**
- `REDIS_HOST`: Redis server host (default: localhost)
- `REDIS_PORT`: Redis server port (default: 6379)
- `REDIS_DB`: Redis database number (default: 0)

#### **AWS Configuration (Optional)**
- `AWS_ACCESS_KEY_ID`: AWS access key for CloudWatch logging
- `AWS_SECRET_ACCESS_KEY`: AWS secret key for CloudWatch logging
- `AWS_CLOUD_WATCH_METRIC_NAMESPACE`: CloudWatch metric namespace
- `AWS_CLOUD_WATCH_LOG_GROUP`: CloudWatch log group name
- `AWS_CLOUD_WATCH_LOG_STREAM`: CloudWatch log stream name

## 🏥 Health Monitoring

### **Automatic Health Checks**
- Monitors Azure OpenAI deployments every 5 minutes
- Automatic failover between primary and secondary regions
- Health status stored in Redis for persistence

### **Manual Health Checks**
```bash
# Check current health status
curl -X GET "http://localhost:8001/api/v1/health/status" \
  -H "Authorization: Token your-api-key"

# Update health status
curl -X POST "http://localhost:8001/api/v1/health/update" \
  -H "Authorization: Token your-api-key"
```

### **Health Monitoring Script**
```bash
# Run health monitoring manually
python health_monitor.py
```

## 🚀 Deployment

### **Production Checklist**
- [ ] Set secure `API_KEY` in environment variables
- [ ] Configure Azure OpenAI endpoints and keys
- [ ] Set up Redis server
- [ ] Configure AWS CloudWatch (optional)
- [ ] Set up health monitoring cron job
- [ ] Configure proper logging
- [ ] Set up SSL/TLS certificates
- [ ] Configure reverse proxy (nginx)
- [ ] Set up monitoring and alerting

### **Docker Deployment**
```dockerfile
# Example Dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]
```

## 📊 Testing

### **API Testing**
```bash
# Test chat endpoint
curl -X POST "http://localhost:8001/api/v1/chat" \
  -H "Authorization: Token your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user",
    "message": "Hello, I need someone to talk to",
    "session_id": "test_session"
  }'
```

### **Health Monitoring Test**
```bash
# Test health monitoring
python health_monitor.py
```

## 🔍 Troubleshooting

### **Common Issues**
1. **API Key Error**: Ensure `API_KEY` is set in environment variables
2. **Redis Connection**: Verify Redis server is running
3. **Azure OpenAI**: Check API keys and endpoints
4. **Health Monitoring**: Verify cron job is configured

### **Logs**
- Application logs: Check console output
- Health monitoring logs: Check `health_monitor.py` output
- Redis logs: Check Redis server logs

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

This application provides emotional support and is not a substitute for professional mental health care. In crisis situations, please contact appropriate emergency services or mental health professionals. 