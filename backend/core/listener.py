import speech_recognition as sr
import threading
from typing import Callable

WAKE_WORD = "hello vivu"

class VoiceListener:
    """
    Continuously listens to the microphone in a background thread.
    Fires callbacks for transcribed text and status changes.
    """

    def __init__(
        self,
        on_transcript: Callable[[str, str], None],  # (role, text)
        on_status: Callable[[str], None],            # status string
    ):
        self.on_transcript = on_transcript
        self.on_status = on_status
        self._running = False
        self._thread: threading.Thread | None = None
        self.recognizer = sr.Recognizer()
        self.recognizer.pause_threshold = 0.5  # Faster response
        self.recognizer.energy_threshold = 100 # Much more sensitive
        self.recognizer.dynamic_energy_threshold = True

    def start(self):
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def _listen_loop(self):
        mic = sr.Microphone()
        with mic as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)

        while self._running:
            try:
                with mic as source:
                    self.on_status("listening")
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)

                self.on_status("thinking")
                text = ""
                try:
                    text = self.recognizer.recognize_google(audio).lower().strip()
                    print(f"\n[Microphone] Heard: '{text}'")
                except sr.UnknownValueError:
                    print("\n[Microphone] Audio heard, but couldn't understand the words. Please speak louder/clearer.")
                
                if text:
                    self.on_transcript("user", text)

            except sr.WaitTimeoutError:
                # No speech detected — just keep looping
                pass
            except sr.RequestError as e:
                self.on_status("error")
                print(f"[Listener] Google SR error: {e}")
            except OSError as e:
                print(f"[Listener] Microphone error: {e}")
                break
