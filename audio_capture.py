"""
File: audio_capture.py
Location: C:\MeetingAssistant\audio_capture.py
FIXED VERSION - Now working with your microphone
"""
import pyaudio
import numpy as np
import queue
import threading
import time
import json
import wave

class AudioCapturer:
    def __init__(self, config_file="config.json"):
        print("🎤 Initializing Audio Capturer...")
        
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        # Audio settings
        self.CHUNK = config['audio']['chunk_size']
        self.FORMAT = pyaudio.paInt16
        self.CHANNELS = 1
        self.RATE = config['audio']['sample_rate']
        self.VOLUME_THRESHOLD = config['audio']['volume_threshold']
        self.DEVICE_INDEX = config['audio'].get('device_index', None)
        
        # Recording settings
        self.SILENCE_LIMIT = config['audio'].get('silence_limit', 1.5)
        self.MIN_RECORDING_TIME = config['audio'].get('min_recording_time', 0.8)
        
        # State
        self.audio_queue = queue.Queue(maxsize=10)
        self.is_recording = False
        self.p = pyaudio.PyAudio()
        
        # List available devices
        print("\n📋 Available audio devices:")
        for i in range(self.p.get_device_count()):
            dev = self.p.get_device_info_by_index(i)
            if dev['maxInputChannels'] > 0:
                print(f"  Device {i}: {dev['name']} (Inputs: {dev['maxInputChannels']})")
        
        print(f"\n✅ Audio capturer ready")
        print(f"   Rate: {self.RATE}Hz, Chunk: {self.CHUNK}")
        print(f"   Device: {self.DEVICE_INDEX if self.DEVICE_INDEX else 'Default'}")
    
    def start_capture(self):
        """Start capturing audio"""
        if self.is_recording:
            return
            
        self.is_recording = True
        self.capture_thread = threading.Thread(target=self._capture_loop)
        self.capture_thread.daemon = True
        self.capture_thread.start()
        print("🔊 Listening for questions...")
    
    def _capture_loop(self):
        """Main capture loop"""
        try:
            stream = self.p.open(
                format=self.FORMAT,
                channels=self.CHANNELS,
                rate=self.RATE,
                input=True,
                input_device_index=self.DEVICE_INDEX,
                frames_per_buffer=self.CHUNK
            )
        except Exception as e:
            print(f"❌ Failed to open audio stream: {e}")
            print("⚠️  Trying default device...")
            stream = self.p.open(
                format=self.FORMAT,
                channels=self.CHANNELS,
                rate=self.RATE,
                input=True,
                frames_per_buffer=self.CHUNK
            )
        
        print("🎤 Microphone ready. Speak now...")
        
        frames = []
        is_speaking = False
        silence_chunks = 0
        recording_start = 0
        
        while self.is_recording:
            try:
                # Read audio chunk
                data = stream.read(self.CHUNK, exception_on_overflow=False)
                audio_array = np.frombuffer(data, dtype=np.int16)
                
                # Calculate volume (RMS)
                if len(audio_array) > 0:
                    volume = np.sqrt(np.mean(np.square(audio_array.astype(np.float32))))
                else:
                    volume = 0
                
                # Volume-based voice detection
                if volume > self.VOLUME_THRESHOLD:
                    if not is_speaking:
                        # Start recording
                        is_speaking = True
                        frames = [data]
                        silence_chunks = 0
                        recording_start = time.time()
                        print("\n🔊 Voice detected! Recording...")
                    else:
                        # Continue recording
                        frames.append(data)
                        silence_chunks = 0
                else:
                    # Silence
                    if is_speaking:
                        frames.append(data)
                        silence_chunks += 1
                        
                        # Calculate durations
                        silence_duration = (silence_chunks * self.CHUNK) / self.RATE
                        recording_duration = time.time() - recording_start
                        
                        # Stop if silence too long AND we have enough audio
                        if silence_duration > self.SILENCE_LIMIT and recording_duration > self.MIN_RECORDING_TIME:
                            print(f"⏹️  Finished recording ({recording_duration:.1f}s)")
                            self._process_audio(frames)
                            is_speaking = False
                            frames = []
                        
                        # Auto-stop if recording too long
                        elif recording_duration > 15:  # Max 15 seconds
                            print("⏱️  Max recording time reached (15s)")
                            self._process_audio(frames)
                            is_speaking = False
                            frames = []
                
            except Exception as e:
                print(f"⚠️  Audio error: {e}")
                time.sleep(0.01)
        
        # Cleanup
        stream.stop_stream()
        stream.close()
        print("🛑 Audio capture stopped")
    
    def _process_audio(self, frames):
        """Process and queue audio"""
        try:
            audio_data = b''.join(frames)
            audio_duration = len(audio_data) / (self.RATE * 2)  # 16-bit = 2 bytes
            
            if audio_duration >= self.MIN_RECORDING_TIME:
                print(f"📦 Queuing audio: {len(audio_data)} bytes ({audio_duration:.1f}s)")
                self.audio_queue.put(audio_data)
            else:
                print(f"⚠️  Audio too short: {audio_duration:.1f}s")
        except Exception as e:
            print(f"❌ Processing error: {e}")
    
    def get_audio_chunk(self):
        """Get audio from queue"""
        try:
            return self.audio_queue.get(timeout=1)
        except queue.Empty:
            return None
    
    def save_temp_audio(self, audio_data):
        """Save audio to temporary WAV file"""
        temp_file = "temp_recording.wav"
        
        try:
            with wave.open(temp_file, 'wb') as wf:
                wf.setnchannels(self.CHANNELS)
                wf.setsampwidth(2)  # 16-bit audio
                wf.setframerate(self.RATE)
                wf.writeframes(audio_data)
            
            return temp_file
        except Exception as e:
            print(f"❌ Error saving audio: {e}")
            return None
    
    def stop_capture(self):
        """Stop audio capture"""
        self.is_recording = False
        if hasattr(self, 'capture_thread'):
            self.capture_thread.join(timeout=2)
        self.p.terminate()
        print("🛑 Audio system stopped")

# Test function
if __name__ == "__main__":
    print("\n🔧 Testing audio capture...")
    capturer = AudioCapturer()
    capturer.start_capture()
    
    try:
        count = 0
        while count < 3:
            audio = capturer.get_audio_chunk()
            if audio:
                print(f"\n✅ Got audio #{count+1}: {len(audio)} bytes")
                # Save to file for testing
                filename = capturer.save_temp_audio(audio)
                if filename:
                    print(f"💾 Saved to: {filename}")
                count += 1
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\n\n🛑 Test interrupted")
    finally:
        capturer.stop_capture()
    
    print("\n✅ Audio test complete!")