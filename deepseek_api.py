"""
File: deepseek_api.py
Location: C:\MeetingAssistant\deepseek_api.py
FIXED VERSION - Correct Gemini API format
"""
import requests
import json
import time

class DeepSeekHandler:
    def __init__(self, config_file="config.json"):
        print("🔧 Initializing AI Handler (Google Gemini)...")
        
        # Load config
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
        except:
            print("❌ Failed to load config.json")
            config = {}
        
        # Get API key
        self.api_key = config.get('gemini_api_key', '')
        
        if not self.api_key:
            print("❌ No Gemini API key found!")
            print("   Please add your Gemini API key to config.json")
            self.api_key = None
            return
        
        print(f"✅ Using Google Gemini API")
        print(f"   Key: {self.api_key[:15]}...")
        
        # Test connection with SIMPLE test
        if self.test_connection_simple():
            print("✅ Gemini API connected successfully!")
        else:
            print("❌ Gemini API connection failed")
            print("   Testing alternative method...")
            
            if self.test_connection_alternative():
                print("✅ Gemini API connected (alternative method)!")
            else:
                print("❌ All connection attempts failed")
                self.api_key = None
                return
        
        # Response settings
        self.response_settings = config.get('response_settings', {
            "max_tokens": 200,
            "temperature": 0.7,
            "system_prompt": "You are a helpful meeting assistant. Answer concisely in 1-2 sentences."
        })
        
        # Conversation history
        self.conversation_history = []
        
        print("🤖 AI handler ready!")
    
    def test_connection_simple(self):
        """Simple test connection"""
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={self.api_key}"
            
            data = {
                "contents": [{
                    "parts": [{"text": "Say hello"}]
                }]
            }
            
            response = requests.post(url, json=data, timeout=10)
            return response.status_code == 200
            
        except Exception as e:
            print(f"   Test error: {e}")
            return False
    
    def test_connection_alternative(self):
        """Alternative test method"""
        try:
            # Try different endpoint format
            url = "https://generativelanguage.googleapis.com/v1/models/gemini-pro:generateContent"
            params = {"key": self.api_key}
            
            data = {
                "contents": [{
                    "parts": [{"text": "Hello"}]
                }]
            }
            
            response = requests.post(url, params=params, json=data, timeout=10)
            return response.status_code == 200
            
        except:
            return False
    
    def get_response(self, question):
        """Get response from Gemini"""
        if not self.api_key:
            return "Error: Gemini API key not configured.", 0
        
        start_time = time.time()
        
        try:
            print(f"🤖 Asking Gemini: {question[:50]}...")
            
            # Use the working endpoint format
            url = "https://generativelanguage.googleapis.com/v1/models/gemini-pro:generateContent"
            params = {"key": self.api_key}
            
            # Simple prompt format that definitely works
            prompt = f"""You are a helpful meeting assistant. Answer concisely in 1-2 sentences.

Question: {question}

Answer:"""
            
            data = {
                "contents": [{
                    "parts": [{"text": prompt}]
                }],
                "generationConfig": {
                    "temperature": 0.7,
                    "maxOutputTokens": 200,
                    "topP": 1,
                    "topK": 40
                },
                "safetySettings": [
                    {
                        "category": "HARM_CATEGORY_HARASSMENT",
                        "threshold": "BLOCK_NONE"
                    },
                    {
                        "category": "HARM_CATEGORY_HATE_SPEECH", 
                        "threshold": "BLOCK_NONE"
                    },
                    {
                        "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                        "threshold": "BLOCK_NONE"
                    },
                    {
                        "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                        "threshold": "BLOCK_NONE"
                    }
                ]
            }
            
            response = requests.post(url, params=params, json=data, timeout=30)
            
            print(f"   API Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                
                if 'candidates' in result and result['candidates']:
                    answer = result['candidates'][0]['content']['parts'][0]['text']
                    response_time = time.time() - start_time
                    
                    print(f"✅ Gemini response in {response_time:.2f}s")
                    return answer.strip(), response_time
                else:
                    error_msg = "No response in API result"
                    print(f"❌ {error_msg}")
                    return error_msg, 0
            
            else:
                error_msg = f"API Error {response.status_code}: {response.text[:100]}"
                print(f"❌ {error_msg}")
                return error_msg, 0
                
        except requests.exceptions.Timeout:
            error_msg = "❌ Request timeout"
            print(error_msg)
            return error_msg, 0
        except Exception as e:
            error_msg = f"❌ Error: {str(e)}"
            print(error_msg)
            return error_msg, 0
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        print("🗑️  Conversation history cleared")

# Test the connection immediately
if __name__ == "__main__":
    print("\n🧪 Testing Gemini API connection...")
    
    # First, try to load config
    try:
        with open("config.json", "r") as f:
            config = json.load(f)
        
        api_key = config.get('gemini_api_key', '')
        
        if not api_key:
            print("❌ No API key in config.json")
        else:
            print(f"📋 Key found: {api_key[:15]}...")
            
            # Test connection
            handler = DeepSeekHandler()
            
            if handler.api_key:
                print("\n✅ Connection test successful!")
                print("🤖 Testing with a question...")
                
                answer, time_taken = handler.get_response("What is AI?")
                
                print(f"⏱️  Response time: {time_taken:.2f}s")
                print(f"💬 Answer: {answer[:100]}...")
            else:
                print("❌ Connection failed")
                
    except Exception as e:
        print(f"❌ Test failed: {e}")
    
    print("\n✅ Test complete!")
    input("\nPress Enter to exit...")