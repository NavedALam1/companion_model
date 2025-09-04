# 🚀 Companion Frontend

A simple web-based frontend for testing the Companion API with Kety, your Hinglish AI companion.

## 📋 Features

- **Real-time Chat**: Chat with Kety in real-time
- **Mood Detection**: See detected mood from your messages
- **Session Management**: Automatic session ID generation
- **User Management**: Change user ID to test different users
- **Beautiful UI**: Modern, responsive design
- **Error Handling**: Clear error messages if server is down

## 🛠️ Setup

### Prerequisites
1. **Redis Server**: Make sure Redis is running
2. **Python Dependencies**: Install requirements
3. **Companion Server**: The backend should be running

### Quick Start

#### Option 1: Automatic Setup (Recommended)
```bash
# Navigate to Companion directory
cd Companion

# Run the automatic setup script
python start_frontend.py
```

This will:
- ✅ Start the Companion server
- ✅ Open the frontend in your browser
- ✅ Show you the server status

#### Option 2: Manual Setup
```bash
# 1. Start the Companion server
cd Companion
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload

# 2. Open frontend.html in your browser
# Navigate to: file:///path/to/Companion/frontend.html
```

## 🎯 How to Use

### 1. **Start the Application**
- Run `python start_frontend.py`
- The browser will open automatically
- You'll see the chat interface

### 2. **Chat with Kety**
- Type your message in the input box
- Press Enter or click Send
- Kety will respond in Hinglish style
- Mood detection will show below Kety's messages

### 3. **Test Different Users**
- Change the User ID in the top bar
- Each user gets their own conversation history
- Session ID changes automatically

### 4. **Features to Test**
- **Memory**: Ask Kety to remember your name
- **Mood Detection**: Try messages like "I'm sad" or "I'm happy"
- **Long Conversations**: Chat for a while to test summarization
- **Session Management**: Refresh the page to start a new session

## 🎨 UI Features

### **Chat Interface**
- **User Messages**: Blue gradient bubbles on the right
- **Kety Messages**: White bubbles on the left
- **Timestamps**: Each message shows the time
- **Mood Indicators**: Color-coded mood badges

### **Mood Colors**
- 🟢 **Happy**: Green background
- 🔴 **Sad**: Red background  
- 🟡 **Anxious**: Yellow background
- 🔴 **Stressed**: Red background
- 🔴 **Angry**: Red background
- ⚪ **Neutral**: Gray background

### **Loading States**
- Animated typing indicator
- Disabled input during processing
- Error messages if server is down

## 🔧 Configuration

### **API Settings**
The frontend connects to:
- **URL**: `http://localhost:8001`
- **API Key**: `Token naijbcwhcw90ok2498yjkenf298hqwkjv`
- **Endpoint**: `/chat`

### **Customization**
You can modify these in the JavaScript:
```javascript
this.apiUrl = 'http://localhost:8001';
this.apiKey = 'Token naijbcwhcw90ok2498yjkenf298hqwkjv';
```

## 🐛 Troubleshooting

### **Server Not Starting**
```bash
# Check if Redis is running
redis-cli ping

# Install dependencies
pip install -r requirements.txt

# Check environment variables
echo $OPENAI_API_KEY
```

### **Frontend Not Loading**
- Make sure `frontend.html` exists in the Companion directory
- Check browser console for errors
- Try opening the file directly in browser

### **API Errors**
- Check if server is running on port 8001
- Verify API key in the frontend matches server
- Check server logs for errors

## 📱 Mobile Testing

The frontend is responsive and works on mobile devices:
- Open the frontend on your phone
- Make sure your phone and computer are on the same network
- Change the API URL to your computer's IP address

## 🎯 Test Scenarios

### **Basic Chat**
```
You: "Hello Kety!"
Kety: "Hey! Kaise ho? Kya haal hai? 😊"
```

### **Memory Test**
```
You: "My name is Rahul"
Kety: "Nice to meet you, Rahul! Toh aaj kya plan hai? 😊"
You: "What's my name?"
Kety: "Tumne apna naam Rahul bataya tha! Kya koi khaas baat hai aaj? 😊"
```

### **Mood Detection**
```
You: "I'm feeling sad today"
Kety: "Arey yaar, kya hua? Kuch share karna chahte ho? 😔"
[Mood: SAD]
```

### **Long Conversation**
- Chat for 20+ messages
- Test summarization functionality
- Check if Kety remembers context

## 🚀 Next Steps

This is a temporary frontend for testing. For production, consider:
- **React/Vue.js**: More robust frontend framework
- **WebSocket**: Real-time communication
- **User Authentication**: Proper user management
- **Mobile App**: Native iOS/Android app
- **Voice Chat**: Audio input/output
- **File Upload**: Image/audio sharing

## 📞 Support

If you encounter issues:
1. Check the server logs
2. Verify Redis is running
3. Ensure all dependencies are installed
4. Check browser console for errors

---

**Happy chatting with Kety! 🎉** 