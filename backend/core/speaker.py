import pyttsx3
import threading

# Use a lock so only one utterance plays at a time
_lock = threading.Lock()
_engine = None


def _get_engine():
    global _engine
    if _engine is None:
        _engine = pyttsx3.init()
        # Set a British male–style voice
        voices = _engine.getProperty("voices")
        # Try to select a male voice; fall back to first available
        selected = voices[0]
        for v in voices:
            name = (v.name or "").lower()
            if "male" in name or "david" in name or "mark" in name or "zira" not in name:
                selected = v
                break
        _engine.setProperty("voice", selected.id)
        _engine.setProperty("rate", 175)    # Speaking speed
        _engine.setProperty("volume", 1.0)  # Full volume
    return _engine


def speak(text: str):
    """Speak the given text synchronously (blocking, thread-safe)."""
    def _speak():
        with _lock:
            try:
                engine = _get_engine()
                engine.say(text)
                engine.runAndWait()
            except Exception as e:
                print(f"[Speaker] Error: {e}")

    t = threading.Thread(target=_speak, daemon=True)
    t.start()
    t.join()


def speak_async(text: str):
    """Speak the given text asynchronously (non-blocking)."""
    t = threading.Thread(target=speak, args=(text,), daemon=True)
    t.start()
