import threading
import time
import re

try:
    import speech_recognition as sr
except ImportError:
    sr = None

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None


class VoiceAssistant:
    """Handle voice input, wake-word listening, and FRIDAY speech output."""

    def __init__(self, ui, ai_engine, command_processor, memory, monitor):
        self.ui = ui
        self.ai_engine = ai_engine
        self.command_processor = command_processor
        self.memory = memory
        self.monitor = monitor
        self.recognizer = sr.Recognizer() if sr else None
        self.microphone = None
        self.running = False
        self.voice_engine = pyttsx3.init() if pyttsx3 else None
        self._setup_voice_engine()

    def _setup_voice_engine(self):
        if not self.voice_engine:
            return
        voices = self.voice_engine.getProperty("voices")
        if voices:
            self.voice_engine.setProperty("voice", voices[0].id)
        self.voice_engine.setProperty("rate", 158)
        self.voice_engine.setProperty("volume", 0.9)

    def start_listening(self):
        if not self.recognizer:
            self.ui.append_ai_response("Voice recognition is not available. Install SpeechRecognition.")
            return
        try:
            self.microphone = sr.Microphone()
        except Exception:
            self.ui.append_ai_response("Microphone is unavailable. Check your audio device.")
            return

        self.running = True
        thread = threading.Thread(target=self._listen_loop, daemon=True)
        thread.start()

    def stop_listening(self):
        self.running = False

    def _listen_loop(self):
        self.ui.set_mic_status(True)
        while self.running:
            try:
                with self.microphone as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.6)
                    audio = self.recognizer.listen(source, phrase_time_limit=6)
                phrase = self.recognizer.recognize_google(audio)
                phrase = phrase.lower().strip()
                if "hey friday" in phrase:
                    self.ui.set_ai_status("Listening")
                    self.ui.append_ai_response("Yes, I am here.")
                    cleaned = re.sub(r"hey friday", "", phrase).strip()
                    if cleaned:
                        self.process_command(cleaned)
                time.sleep(0.4)
            except sr.UnknownValueError:
                time.sleep(0.5)
            except Exception:
                self.ui.set_mic_status(False)
                time.sleep(2)
        self.ui.set_mic_status(False)

    def process_command(self, phrase: str):
        self.ui.set_ai_status("Processing")
        command_result = self.command_processor.parse_command(phrase)
        if command_result:
            self.ui.append_ai_response(command_result)
            self.speak(command_result)
            self.ui.set_ai_status("Ready")
            return

        def callback(response):
            self.ui.append_ai_response(response)
            self.speak(response)
            self.ui.set_ai_status("Ready")

        self.ai_engine.async_query(phrase, callback)

    def speak(self, text: str):
        if not self.voice_engine:
            return
        thread = threading.Thread(target=self._speak_thread, args=(text,), daemon=True)
        thread.start()

    def _speak_thread(self, text: str):
        try:
            self.voice_engine.say(text)
            self.voice_engine.runAndWait()
        except Exception:
            pass
