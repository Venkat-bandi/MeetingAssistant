"""
File: main.py - UPDATED VERSION
100% Free Meeting Assistant with Local AI
"""
import threading
import time
import sys
import os
import json
import subprocess

print("=" * 60)
print("🤖 MEETING ASSISTANT - 100% FREE (LOCAL AI)")
print("=" * 60)

def check_ollama():
    """Check if Ollama is installed"""
    print("\n🔍 Checking for Ollama (Local AI)...")
    try:
        result = subprocess.run(["ollama", "--version"], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ Ollama installed")
            
            # Check if model exists
            result = subprocess.run(["ollama", "list"], 
                                  capture_output=True, text=True, timeout=5)
            if "llama2" in result.stdout or "mistral" in result.stdout:
                print("✅ AI model found")
                return True
            else:
                print("⚠️  No AI model found. Run: ollama pull llama2")
                return False
    except:
        print("⚠️  Ollama not installed (optional)")
        print("   Install for AI responses: https://ollama.com/")
        return False

# Import our modules
try:
    from audio_capture import AudioCapturer
    from speech_to_text import SpeechProcessor
    from local_ai import LocalAIHandler
    from stealth_display import StealthOverlay
    print("✅ All modules imported successfully")
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure all Python files are in the same directory")
    input("\nPress Enter to exit...")
    sys.exit(1)

class MeetingAssistant:
    def __init__(self):
        print("\n🔧 Initializing Meeting Assistant...")
        
        # Check for config file
        if not os.path.exists("config.json"):
            print("❌ config.json not found!")
            input("\nPress Enter to exit...")
            sys.exit(1)
        
        # Load config
        with open("config.json", "r") as f:
            self.config = json.load(f)
        
        # Check Ollama
        self.ollama_available = check_ollama()
        
        # Initialize components
        print("\n1. Setting up audio capture...")
        self.audio_capturer = AudioCapturer()
        
        print("2. Setting up speech recognition...")
        self.speech_processor = SpeechProcessor()
        
        print("3. Setting up AI handler...")
        self.ai_handler = LocalAIHandler()
        
        print("4. Setting up display...")
        self.display = StealthOverlay()
        
        # Start display in separate thread
        print("5. Starting display thread...")
        self.display_thread = threading.Thread(target=self.display.run, daemon=True)
        self.display_thread.start()
        
        # Give display time to initialize
        time.sleep(2)
        
        # Statistics
        self.questions_processed = 0
        self.total_processing_time = 0
        
        print("\n" + "=" * 60)
        print("✅ MEETING ASSISTANT READY!")
        print("=" * 60)
        print("\n🎤 HOW TO USE:")
        print("1. Speak clearly and ask questions")
        print("2. The system will automatically detect questions")
        print("3. Answers appear in stealth overlay (bottom-right)")
        print("4. Press Ctrl+C to stop")
        print("\n💡 TIP: Pause briefly after asking a question")
        print("=" * 60 + "\n")
    
    def process_question(self, text):
        """Process a single question"""
        print(f"\n❓ Processing question: {text[:50]}...")
        start_time = time.time()
        
        try:
            # Get answer from AI
            answer, ai_time = self.ai_handler.get_response(text)
            
            if answer.startswith("Error"):
                print(f"❌ AI Error: {answer}")
                return
            
            # Update display
            self.display.show_message(text, answer)
            
            # Calculate statistics
            total_time = time.time() - start_time
            self.questions_processed += 1
            self.total_processing_time += total_time
            
            if self.questions_processed > 0:
                avg_time = self.total_processing_time / self.questions_processed
            
            print(f"✅ Answer ready in {total_time:.2f}s")
            print(f"🤖 {answer[:100]}...")
            print("-" * 60)
            
        except Exception as e:
            print(f"❌ Error processing question: {e}")
    
    def main_loop(self):
        """Main processing loop"""
        print("🎤 Starting audio capture...")
        self.audio_capturer.start_capture()
        
        print("\n🔊 LISTENING... Speak now!\n")
        
        try:
            while True:
                # Get audio from queue
                audio_data = self.audio_capturer.get_audio_chunk()
                
                if audio_data:
                    print(f"📦 Processing audio ({len(audio_data)} bytes)")
                    
                    # Transcribe audio
                    text, transcribe_time = self.speech_processor.transcribe_audio_data(audio_data)
                    
                    if text:
                        print(f"📝 Transcribed: {text}")
                        
                        # Check if it's a question
                        if self.speech_processor.is_question(text):
                            # Process in separate thread to avoid blocking
                            thread = threading.Thread(
                                target=self.process_question,
                                args=(text,),
                                daemon=True
                            )
                            thread.start()
                        else:
                            print(f"💭 Not a question: {text[:50]}...")
                    
                    # Clean up temp files
                    temp_file = "temp_recording.wav"
                    if os.path.exists(temp_file):
                        os.remove(temp_file)
                
                # Small delay
                time.sleep(0.1)
                
        except KeyboardInterrupt:
            print("\n\n🛑 Keyboard interrupt detected...")
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")
        finally:
            self.shutdown()
    
    def shutdown(self):
        """Clean shutdown"""
        print("\n" + "=" * 60)
        print("🛑 Shutting down Meeting Assistant...")
        
        # Stop audio capture
        self.audio_capturer.stop_capture()
        
        # Display statistics
        print(f"\n📊 FINAL STATISTICS:")
        print(f"   Questions processed: {self.questions_processed}")
        if self.questions_processed > 0:
            avg_time = self.total_processing_time / self.questions_processed
            print(f"   Average response time: {avg_time:.2f}s")
        
        print("\n✅ Shutdown complete.")
        print("=" * 60)
        
        # Keep the display open
        time.sleep(2)
        sys.exit(0)
    
    def start(self):
        """Start the assistant"""
        self.main_loop()

def main():
    """Entry point"""
    assistant = MeetingAssistant()
    assistant.start()

if __name__ == "__main__":
    main()