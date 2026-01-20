"""
File: test_mic.py
Location: C:\MeetingAssistant\test_mic.py
"""
import pyaudio
import time

print("🎤 Testing microphone...")

# List audio devices
p = pyaudio.PyAudio()

print("\nAvailable audio devices:")
for i in range(p.get_device_count()):
    dev_info = p.get_device_info_by_index(i)
    print(f"Device {i}: {dev_info['name']} - Input channels: {dev_info['maxInputChannels']}")

# Test default microphone
print("\n🔊 Testing default microphone...")
print("Speak for 3 seconds...")

stream = p.open(format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                frames_per_buffer=512)

# Record for 3 seconds
frames = []
for i in range(0, int(16000 / 512 * 3)):
    data = stream.read(512)
    frames.append(data)
    print(f"Chunk {i+1}: {len(data)} bytes", end='\r')

stream.stop_stream()
stream.close()
p.terminate()

print(f"\n✅ Recorded {len(frames)} chunks")
print("Microphone test complete!")
input("Press Enter to exit...")