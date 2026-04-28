import os
import re
import datetime
import subprocess
import webbrowser
import urllib.parse

def execute_command(text: str) -> str | None:
    """
    Interprets a natural-language command and executes a system action.
    Returns an action-result string if a command was handled, otherwise None.
    """
    t = text.lower().strip()

    # --- Time and Date ---
    if any(w in t for w in ["what time", "current time", "tell me the time"]):
        now = datetime.datetime.now()
        return f"The current time is {now.strftime('%I:%M %p')}."

    if any(w in t for w in ["what date", "today's date", "what day", "current date"]):
        now = datetime.datetime.now()
        return f"Today is {now.strftime('%A, %B %d, %Y')}."

    # --- Open Applications ---
    app_map = {
        "chrome":       ["C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
                         "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe"],
        "google chrome": ["C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"],
        "vs code":      ["C:\\Users\\Shweta Tiwari\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe"],
        "vscode":       ["C:\\Users\\Shweta Tiwari\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe"],
        "notepad":      ["notepad.exe"],
        "calculator":   ["calc.exe"],
        "file explorer":["explorer.exe"],
        "explorer":     ["explorer.exe"],
        "task manager": ["taskmgr.exe"],
        "spotify":      ["C:\\Users\\Shweta Tiwari\\AppData\\Roaming\\Spotify\\Spotify.exe"],
        "discord":      ["C:\\Users\\Shweta Tiwari\\AppData\\Local\\Discord\\Update.exe", "--processStart", "Discord.exe"],
    }

    if t.startswith("open "):
        app_name = t[5:].strip()
        for key, paths in app_map.items():
            if key in app_name:
                try:
                    subprocess.Popen(paths)
                    return f"Opening {key.title()} now, sir."
                except FileNotFoundError:
                    # Try the next path option
                    pass
        return f"I couldn't find an application named '{app_name}' on your system."

    # --- Google Search ---
    search_match = re.search(r"(search|google|look up|find)\s+(for\s+)?(.+)", t)
    if search_match:
        query = search_match.group(3).strip()
        url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
        webbrowser.open(url)
        return f"Searching Google for '{query}'."

    # --- YouTube ---
    yt_match = re.search(r"(play|search youtube for|youtube)\s+(.+)", t)
    if yt_match:
        query = yt_match.group(2).strip()
        url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}"
        webbrowser.open(url)
        return f"Opening YouTube and searching for '{query}'."

    # --- Close / kill application ---
    close_match = re.search(r"close\s+(.+)", t)
    if close_match:
        app = close_match.group(1).strip()
        proc_map = {
            "chrome": "chrome.exe",
            "notepad": "notepad.exe",
            "spotify": "Spotify.exe",
            "discord": "Discord.exe",
        }
        for key, proc in proc_map.items():
            if key in app:
                subprocess.run(["taskkill", "/F", "/IM", proc], capture_output=True)
                return f"Closing {key.title()}."

    # --- Volume Control ---
    if "volume up" in t or "increase volume" in t:
        import pyautogui
        for _ in range(5):
            pyautogui.press("volumeup")
        return "Volume increased."

    if "volume down" in t or "decrease volume" in t:
        import pyautogui
        for _ in range(5):
            pyautogui.press("volumedown")
        return "Volume decreased."

    if "mute" in t:
        import pyautogui
        pyautogui.press("volumemute")
        return "Audio muted."

    # No system command matched
    return None
