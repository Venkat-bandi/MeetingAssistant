"""
File: speech_to_text.py
Location: C:\MeetingAssistant\speech_to_text.py
FIXED VERSION - Working speech recognition
"""
import speech_recognition as sr
import json
import time
import os

class SpeechProcessor:
    def __init__(self, config_file="config.json"):
        print("🔧 Initializing Speech Processor...")
        
        # Load config
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
        except:
            config = {}
        
        # Initialize recognizer
        self.recognizer = sr.Recognizer()
        
        # Optimize settings
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8
        
        # For debugging
        self.recognizer.operation_timeout = 5
        
        print("✅ Speech processor ready (Google Speech Recognition)")
    
    def transcribe_audio_file(self, audio_file_path):
        """Transcribe audio from file"""
        if not os.path.exists(audio_file_path):
            print(f"❌ Audio file not found: {audio_file_path}")
            return None, 0
        
        start_time = time.time()
        
        try:
            print(f"📝 Transcribing {audio_file_path}...")
            
            with sr.AudioFile(audio_file_path) as source:
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                # Record the audio
                audio_data = self.recognizer.record(source)
                
                # Transcribe using Google
                text = self.recognizer.recognize_google(audio_data)
            
            processing_time = time.time() - start_time
            print(f"✅ Transcription complete in {processing_time:.2f}s")
            
            return text.strip(), processing_time
            
        except sr.UnknownValueError:
            print("❌ Google Speech Recognition could not understand audio")
            return None, 0
        except sr.RequestError as e:
            print(f"❌ Could not request results from Google: {e}")
            return None, 0
        except Exception as e:
            print(f"❌ Transcription error: {e}")
            return None, 0
    
    def transcribe_audio_data(self, audio_data, sample_rate=16000):
        """Transcribe raw audio data"""
        start_time = time.time()
        
        try:
            # Save to temporary file
            import wave
            temp_file = "temp_audio.wav"
            
            with wave.open(temp_file, 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)  # 16-bit
                wf.setframerate(sample_rate)
                wf.writeframes(audio_data)
            
            # Transcribe the file
            text, _ = self.transcribe_audio_file(temp_file)
            
            # Clean up
            if os.path.exists(temp_file):
                os.remove(temp_file)
            
            return text, time.time() - start_time
            
        except Exception as e:
            print(f"❌ Error in transcribe_audio_data: {e}")
            return None, 0
    
    def is_question(self, text):
        """Check if text is a question"""
        if not text:
            return False
        
        text_lower = text.lower().strip()
        
        # Check for question mark
        if '?' in text_lower:
            return True
        
        # Check for question words at beginning
        question_words = ['what', 'why', 'how', 'when', 'where', 'who', 
                         'which', 'can', 'could', 'would', 'should',
                         'is', 'are', 'do', 'does', 'did', 'will',
                         'may', 'might', 'shall']
        
        words = text_lower.split()
        if words and words[0] in question_words:
            return True
        
        # Check for question patterns
        patterns = [
            "what is", "how to", "can you", "could you",
            "would you", "should we", "do you", "does this",
            "will you", "are you", "is this", "is that",
            "what are", "how do", "how can", "when will",
            "where is", "who is", "why does", "tell me",
            "explain", "describe"
        ]
        
        for pattern in patterns:
            if pattern in text_lower:
                return True
        
        return False

# Test function
if __name__ == "__main__":
    print("\n🔧 Testing speech recognition...")
    processor = SpeechProcessor()
    
    # Test question detection
    test_texts = [
        "what is artificial intelligence",
        "the weather is nice today",
        "how does this work",
        "i like programming",
        "can you help me with this"
    ]
    
    for text in test_texts:
        is_q = processor.is_question(text)
        print(f"'{text[:30]}...' -> {'Question' if is_q else 'Statement'}")
    
    print("\n✅ Speech processor test complete!")