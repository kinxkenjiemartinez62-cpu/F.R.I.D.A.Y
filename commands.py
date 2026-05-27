import os
import webbrowser
import subprocess
import platform
from datetime import datetime

try:
    import requests
except ImportError:
    requests = None

try:
    import psutil
except ImportError:
    psutil = None


class CommandProcessor:
    """Handle built-in commands and external application interactions."""

    def __init__(self, ai_engine):
        self.ai_engine = ai_engine

    def open_website(self, url: str):
        webbrowser.open(url)
        return f"Opening {url}."

    def search_google(self, query: str):
        url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        webbrowser.open(url)
        return f"Searching Google for {query}."

    def search_youtube(self, query: str):
        url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
        webbrowser.open(url)
        return f"Searching YouTube for {query}."

    def get_weather(self, city: str):
        if not requests:
            return "Weather lookup is unavailable because the requests module is not installed."
        try:
            url = f"https://wttr.in/{city}?format=3"
            result = requests.get(url, timeout=8)
            return result.text
        except Exception:
            return "Weather lookup failed. Please check your connection."

    def tell_joke(self):
        return "Why did the AI cross the road? To optimize the path to the other side."

    def tell_fact(self):
        return "FRIDAY remembers that the first computer bug was an actual moth removed from a Harvard Mark II in 1947."

    def open_app(self, name: str):
        system = platform.system().lower()
        try:
            if "chrome" in name.lower():
                subprocess.Popen(["start", "chrome"], shell=True)
                return "Launching Chrome."
            if "notepad" in name.lower():
                subprocess.Popen(["notepad"], shell=True)
                return "Opening Notepad."
            if "explorer" in name.lower() or "file" in name.lower():
                subprocess.Popen(["explorer"], shell=True)
                return "Opening File Explorer."
            return f"I cannot open {name} directly yet, but I am ready to learn the command." 
        except Exception:
            return f"Failed to open {name}."

    def control_volume(self, level: int):
        return f"Volume control is simulated at {level} percent. Use system controls if required."

    def control_brightness(self, level: int):
        return f"Brightness control is simulated at {level} percent. Physical device APIs are recommended." 

    def format_status(self, status: dict):
        cpu = status.get("cpu")
        ram = status.get("ram")
        temp = status.get("temp")
        platform_name = status.get("platform")
        return f"CPU {cpu}% | RAM {ram}% | Temp {temp if temp is not None else 'N/A'}°C | {platform_name}"

    def parse_command(self, phrase: str):
        phrase = phrase.lower()
        if "open youtube" in phrase:
            query = phrase.replace("open youtube", "").strip() or "latest videos"
            return self.search_youtube(query)
        if "open google" in phrase or "search google" in phrase:
            query = phrase.replace("open google", "").replace("search google", "").strip() or "AI assistant"
            return self.search_google(query)
        if "weather" in phrase:
            city = phrase.replace("weather", "").strip() or "your city"
            return self.get_weather(city)
        if "joke" in phrase:
            return self.tell_joke()
        if "fact" in phrase:
            return self.tell_fact()
        if "open" in phrase:
            target = phrase.replace("open", "").strip()
            return self.open_app(target)
        if "screenshot" in phrase:
            filename = f"screenshot_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.png"
            try:
                path = os.path.join(os.getcwd(), filename)
                from system_control import SystemMonitor
                monitor = SystemMonitor()
                monitor.take_screenshot(path)
                return f"Screenshot saved to {path}."
            except Exception:
                return "Screenshot failed."
        return None
