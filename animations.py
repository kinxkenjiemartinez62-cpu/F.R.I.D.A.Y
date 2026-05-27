import random


class Particle:
    """Represents a futuristic floating particle in the HUD background."""

    def __init__(self, canvas, width, height):
        self.canvas = canvas
        self.x = random.randint(0, width)
        self.y = random.randint(0, height)
        self.size = random.randint(2, 5)
        self.speed = random.uniform(0.4, 1.8)
        self.id = canvas.create_oval(self.x, self.y, self.x + self.size, self.y + self.size, fill="#3ef2ff", outline="")

    def update(self, width, height):
        self.y -= self.speed
        self.x += random.uniform(-0.8, 0.8)
        if self.y < -10:
            self.y = height + 10
        if self.x < -10:
            self.x = width + 10
        if self.x > width + 10:
            self.x = -10
        self.canvas.coords(self.id, self.x, self.y, self.x + self.size, self.y + self.size)


class VisualEffects:
    """Provide animated HUD effects for the main interface."""

    @staticmethod
    def create_particles(canvas, count=50):
        width = int(canvas.winfo_width() or 800)
        height = int(canvas.winfo_height() or 600)
        return [Particle(canvas, width, height) for _ in range(count)]

    @staticmethod
    def draw_scan_line(canvas, width, height):
        canvas.delete("scan_line")
        y = height * 0.45
        canvas.create_line(20, y, width - 20, y, fill="#2efcff", width=2, tags="scan_line")

    @staticmethod
    def animate_waveform(canvas, bars=18, width=None, height=None):
        canvas.delete("waveform")
        width = int(width or canvas.winfo_width() or 600)
        height = int(height or canvas.winfo_height() or 120)
        bar_width = max(4, min(14, width // (bars * 4)))
        chart_width = min(width * 0.6, bars * (bar_width + 4))
        x_start = (width - chart_width) / 2
        y_bottom = int(height * 0.85)
        max_height = max(12, int(height * 0.18))
        min_height = 8
        for i in range(bars):
            x = int(x_start + i * (bar_width + 4))
            bar_height = random.randint(min_height, max_height)
            canvas.create_rectangle(x, y_bottom - bar_height, x + bar_width, y_bottom - 2, fill="#34f5ff", outline="#10c5ff", tags="waveform")
