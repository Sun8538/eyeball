"""
Voice Control Module for Smart Eye Control
Handles voice command recognition in background thread
"""

import speech_recognition as sr
import threading
import queue
import time
from config import *


class VoiceController:
    """Handles voice command recognition"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self.command_queue = queue.Queue()
        self.listening = False
        self.thread = None
        
        # Adjust for better recognition
        self.recognizer.energy_threshold = VOICE_ENERGY_THRESHOLD
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.dynamic_energy_adjustment_damping = 0.15
        self.recognizer.dynamic_energy_ratio = 1.5
        self.recognizer.pause_threshold = VOICE_PAUSE_THRESHOLD
        self.recognizer.phrase_threshold = 0.3
        self.recognizer.non_speaking_duration = 0.5
        
        # Additional settings for better accuracy
        self.last_command_time = 0
        self.command_cooldown = 0.5  # Prevent duplicate commands
        
        # Initialize microphone
        try:
            self.microphone = sr.Microphone()
            with self.microphone as source:
                print("🎤 Calibrating microphone for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=2)
                print(f"   Energy threshold set to: {self.recognizer.energy_threshold}")
            print("✅ Voice control initialized!")
        except Exception as e:
            print(f"⚠️ Microphone initialization failed: {e}")
            print("Voice control disabled. Using keyboard only.")
            self.microphone = None
    
    def start_listening(self):
        """Start listening for voice commands in background"""
        if not VOICE_ENABLED or not self.microphone:
            return
        
        self.listening = True
        self.thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.thread.start()
        print("🎤 Voice control active. Say commands like 'click', 'right click', 'stop'")
    
    def stop_listening(self):
        """Stop listening for voice commands"""
        self.listening = False
        if self.thread:
            self.thread.join(timeout=2)
    
    def get_command(self):
        """Get latest voice command (non-blocking)"""
        try:
            return self.command_queue.get_nowait()
        except queue.Empty:
            return None
    
    def _listen_loop(self):
        """Background thread for continuous listening"""
        while self.listening:
            try:
                with self.microphone as source:
                    # Listen with timeout
                    audio = self.recognizer.listen(source, timeout=VOICE_TIMEOUT, phrase_time_limit=3)
                
                try:
                    # Recognize speech
                    text = self.recognizer.recognize_google(audio, language=VOICE_LANGUAGE).lower()
                    
                    # Match to commands
                    command = self._match_command(text)
                    if command:
                        self.command_queue.put(command)
                        print(f"🎤 Voice: '{text}' → {command}")
                
                except sr.UnknownValueError:
                    pass  # Could not understand audio
                except sr.RequestError as e:
                    print(f"⚠️ Voice recognition error: {e}")
                    time.sleep(1)
            
            except sr.WaitTimeoutError:
                pass  # No speech detected, continue
            except Exception as e:
                if self.listening:  # Only print if not intentionally stopped
                    print(f"⚠️ Voice listening error: {e}")
                time.sleep(0.5)
    
    def _match_command(self, text):
        """Match recognized text to command"""
        text = text.lower().strip()
        
        # Check cooldown to prevent duplicate commands
        current_time = time.time()
        if current_time - self.last_command_time < self.command_cooldown:
            return None
        
        for command, keywords in VOICE_COMMANDS.items():
            for keyword in keywords:
                if keyword in text:
                    self.last_command_time = current_time
                    return command
        
        return None
    
    def test_microphone(self):
        """Test microphone by listening once"""
        if not self.microphone:
            print("❌ No microphone available")
            return False
        
        try:
            print("🎤 Say something to test microphone...")
            with self.microphone as source:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=3)
            
            text = self.recognizer.recognize_google(audio, language=VOICE_LANGUAGE)
            print(f"✅ Heard: '{text}'")
            return True
        
        except sr.WaitTimeoutError:
            print("⚠️ No speech detected")
            return False
        except Exception as e:
            print(f"❌ Test failed: {e}")
            return False


# Quick test function
if __name__ == "__main__":
    print("Voice Control Test")
    print("=" * 50)
    
    vc = VoiceController()
    
    if vc.microphone:
        print("\nTesting microphone...")
        vc.test_microphone()
        
        print("\nStarting voice recognition (say 'stop' to quit)...")
        vc.start_listening()
        
        try:
            while True:
                cmd = vc.get_command()
                if cmd:
                    print(f"✅ Command received: {cmd}")
                    if cmd == 'stop':
                        break
                time.sleep(0.1)
        except KeyboardInterrupt:
            pass
        
        vc.stop_listening()
        print("\n✅ Test complete!")
    else:
        print("\n❌ Voice control not available")
