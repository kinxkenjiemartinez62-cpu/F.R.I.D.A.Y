import os
import logging
from ui import FridayUI
from ai_engine import AIEngine
from voice import VoiceAssistant
from commands import CommandProcessor
from memory import MemoryManager
from system_control import SystemMonitor

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
MEMORY_FILE = os.path.join(ROOT_DIR, "memory.json")
LOG_FILE = os.path.join(ROOT_DIR, "friday.log")

try:
    with open(LOG_FILE, "a", encoding="utf-8") as _:
        pass
except IOError:
    pass


def run():
    """Initialize the cinematic FRIDAY assistant and start the UI loop."""
    memory = MemoryManager(MEMORY_FILE)
    ai_engine = AIEngine(memory)
    command_processor = CommandProcessor(ai_engine)
    system_monitor = SystemMonitor()

    app = FridayUI(ai_engine, command_processor, system_monitor)
    voice_agent = VoiceAssistant(app, ai_engine, command_processor, memory, system_monitor)

    app.register_voice(voice_agent)
    app.after(1000, app.start_boot_sequence)
    voice_agent.start_listening()
    app.mainloop()


if __name__ == "__main__":
    run()
