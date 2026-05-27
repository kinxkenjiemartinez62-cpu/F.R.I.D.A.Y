import json
import os
from datetime import datetime


class MemoryManager:
    """Manage conversation memory persistence and context for FRIDAY."""

    def __init__(self, filename: str):
        self.filename = filename
        self.data = {"conversation": [], "created_at": datetime.utcnow().isoformat()}
        self.load_memory()

    def load_memory(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r", encoding="utf-8") as handle:
                    self.data = json.load(handle)
            except (json.JSONDecodeError, IOError):
                self.data = {"conversation": [], "created_at": datetime.utcnow().isoformat()}
        else:
            self.save_memory()

    def save_memory(self):
        try:
            with open(self.filename, "w", encoding="utf-8") as handle:
                json.dump(self.data, handle, indent=2)
        except IOError:
            pass

    def add_message(self, role: str, content: str):
        entry = {"role": role, "content": content, "timestamp": datetime.utcnow().isoformat()}
        self.data.setdefault("conversation", []).append(entry)
        self.save_memory()

    def get_context(self, limit: int = 8):
        return self.data.get("conversation", [])[-limit:]
