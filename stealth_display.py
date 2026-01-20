"""
File: stealth_display.py
Location: C:\MeetingAssistant\stealth_display.py
FIXED VERSION - Working stealth display
"""
import tkinter as tk
from tkinter import ttk
import json
import threading
import time
import queue

class StealthOverlay:
    def __init__(self, config_file="config.json"):
        print("🔧 Initializing Stealth Display...")
        
        # Load config
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
        except:
            config = {}
        
        self.display_config = config.get('display', {
            "position": "bottom-right",
            "opacity": 0.9,
            "width": 450,
            "height": 350
        })
        
        # Message queue
        self.message_queue = queue.Queue()
        
        # Create window in main thread
        self.root = None
        self._init_window()
        
        print("✅ Stealth display ready")
    
    def _init_window(self):
        """Initialize the Tkinter window"""
        self.root = tk.Tk()
        self.root.title("System Monitor")  # Disguised title
        
        # Stealth settings
        self.root.overrideredirect(True)  # No window borders
        self.root.attributes('-topmost', True)  # Always on top
        self.root.attributes('-alpha', self.display_config.get('opacity', 0.9))
        
        # Position window
        self._set_position()
        
        # Dark theme colors
        self.bg_color = '#1e1e1e'
        self.text_color = '#ffffff'
        self.accent_color = '#00ff00'
        self.frame_color = '#2d2d2d'
        
        # Setup UI
        self._setup_ui()
        
        # Start update thread
        self.update_thread = threading.Thread(target=self._update_loop, daemon=True)
        self.update_thread.start()
    
    def _set_position(self):
        """Set window position based on config"""
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        width = self.display_config.get('width', 450)
        height = self.display_config.get('height', 350)
        
        position = self.display_config.get('position', 'bottom-right')
        
        if position == 'bottom-right':
            x = screen_width - width - 20
            y = screen_height - height - 50
        elif position == 'top-right':
            x = screen_width - width - 20
            y = 50
        elif position == 'bottom-left':
            x = 20
            y = screen_height - height - 50
        else:  # top-left
            x = 20
            y = 50
        
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def _setup_ui(self):
        """Setup the user interface"""
        # Configure window background
        self.root.configure(bg=self.bg_color)
        
        # Main container
        main_frame = tk.Frame(self.root, bg=self.bg_color)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Title
        title_label = tk.Label(
            main_frame,
            text="System Assistant",
            font=('Segoe UI', 11, 'bold'),
            fg=self.accent_color,
            bg=self.bg_color
        )
        title_label.pack(anchor='w', pady=(0, 10))
        
        # Question section
        question_frame = tk.LabelFrame(
            main_frame,
            text=" Detected Question ",
            font=('Segoe UI', 9),
            fg=self.text_color,
            bg=self.frame_color,
            relief='flat'
        )
        question_frame.pack(fill='x', pady=(0, 10))
        
        self.question_text = tk.Text(
            question_frame,
            height=4,
            width=50,
            font=('Consolas', 9),
            wrap='word',
            bg=self.frame_color,
            fg=self.text_color,
            relief='flat',
            borderwidth=0,
            highlightthickness=0
        )
        self.question_text.pack(fill='both', expand=True, padx=5, pady=5)
        self.question_text.insert('1.0', "Listening for questions...")
        self.question_text.config(state='disabled')
        
        # Answer section
        answer_frame = tk.LabelFrame(
            main_frame,
            text=" Assistant Response ",
            font=('Segoe UI', 9),
            fg=self.accent_color,
            bg=self.frame_color,
            relief='flat'
        )
        answer_frame.pack(fill='both', expand=True)
        
        self.answer_text = tk.Text(
            answer_frame,
            height=6,
            width=50,
            font=('Consolas', 9),
            wrap='word',
            bg=self.frame_color,
            fg=self.accent_color,
            relief='flat',
            borderwidth=0,
            highlightthickness=0
        )
        self.answer_text.pack(fill='both', expand=True, padx=5, pady=5)
        self.answer_text.insert('1.0', "Ready to answer...")
        self.answer_text.config(state='disabled')
        
        # Status bar
        self.status_var = tk.StringVar(value="Status: Ready")
        status_bar = tk.Label(
            main_frame,
            textvariable=self.status_var,
            font=('Segoe UI', 8),
            fg='#888888',
            bg=self.bg_color,
            anchor='w'
        )
        status_bar.pack(side='bottom', fill='x', pady=(10, 0))
        
        # Close button (hidden but accessible)
        close_btn = tk.Button(
            main_frame,
            text="✕",
            font=('Arial', 8),
            command=self.close,
            bg=self.bg_color,
            fg='#888888',
            relief='flat',
            borderwidth=0
        )
        close_btn.place(x=width-30, y=5)
    
    def _update_loop(self):
        """Update loop running in background thread"""
        while True:
            try:
                # Check for new messages
                if not self.message_queue.empty():
                    question, answer = self.message_queue.get_nowait()
                    self._update_display(question, answer)
                
                # Update status with time
                current_time = time.strftime("%H:%M:%S")
                self.status_var.set(f"Last update: {current_time}")
                
                # Update the window
                self.root.update_idletasks()
                time.sleep(0.1)
                
            except Exception as e:
                print(f"⚠️  Display update error: {e}")
                time.sleep(1)
    
    def _update_display(self, question, answer):
        """Update the display with new content"""
        try:
            # Enable editing
            self.question_text.config(state='normal')
            self.answer_text.config(state='normal')
            
            # Clear and update
            self.question_text.delete('1.0', tk.END)
            self.question_text.insert('1.0', question)
            
            self.answer_text.delete('1.0', tk.END)
            self.answer_text.insert('1.0', answer)
            
            # Disable editing
            self.question_text.config(state='disabled')
            self.answer_text.config(state='disabled')
            
            print(f"🖥️  Display updated with new answer")
            
        except Exception as e:
            print(f"❌ Error updating display: {e}")
    
    def show_message(self, question, answer):
        """Public method to add message to display"""
        self.message_queue.put((question, answer))
    
    def run(self):
        """Start the display"""
        print("🖥️  Starting stealth overlay...")
        self.root.mainloop()
    
    def close(self):
        """Close the display"""
        print("🛑 Closing display...")
        self.root.quit()
        self.root.destroy()

# Test function
if __name__ == "__main__":
    print("\n🔧 Testing stealth display...")
    overlay = StealthOverlay()
    
    # Test with sample messages
    def test_messages():
        time.sleep(2)
        overlay.show_message(
            "What is artificial intelligence?",
            "AI is the simulation of human intelligence in machines that are programmed to think and learn."
        )
        time.sleep(3)
        overlay.show_message(
            "How does machine learning work?",
            "Machine learning uses algorithms to parse data, learn from it, and make predictions or decisions."
        )
    
    # Start test in background
    test_thread = threading.Thread(target=test_messages, daemon=True)
    test_thread.start()
    
    # Run the display
    overlay.run()
    
    print("\n✅ Display test complete!")