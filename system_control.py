import psutil
import platform
import time
from datetime import datetime

try:
    from PIL import ImageGrab
except ImportError:
    ImageGrab = None


class SystemMonitor:
    """Monitor system performance and provide hardware status updates."""

    def __init__(self):
        self.last_update = datetime.utcnow()

    def get_cpu_usage(self):
        return psutil.cpu_percent(interval=0.5)

    def get_ram_usage(self):
        memory = psutil.virtual_memory()
        return memory.percent

    def get_temperature(self):
        try:
            sensors = psutil.sensors_temperatures()
            for key, entries in sensors.items():
                if entries:
                    return round(entries[0].current, 1)
        except Exception:
            pass
        return None

    def get_system_status(self):
        status = {
            "cpu": self.get_cpu_usage(),
            "ram": self.get_ram_usage(),
            "temp": self.get_temperature(),
            "platform": platform.system(),
        }
        return status

    def take_screenshot(self, filepath: str):
        if ImageGrab is None:
            raise RuntimeError("Pillow is required for screenshots.")
        image = ImageGrab.grab()
        image.save(filepath)
        return filepath
