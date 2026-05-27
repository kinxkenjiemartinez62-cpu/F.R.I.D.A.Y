import os
import threading
from openai import OpenAI


class AIEngine:
    def __init__(self, memory):
        self.memory = memory

        self.client = OpenAI(
            api_key=os.getenv("OPENROUTER_API_KEY"),
            base_url="https://openrouter.ai/api/v1",
        )

        self.default_model = "openai/gpt-oss-20b:free"

    def create_prompt(self, user_text: str):
        context = self.memory.get_context()

        messages = [
            {
                "role": "system",
                "content": "You are FRIDAY, an advanced cinematic AI assistant inspired by Tony Stark's HUD."
            }
        ]

        messages.extend(context)
        messages.append({"role": "user", "content": user_text})

        return messages

    def query(self, prompt: str):
        self.memory.add_message("user", prompt)

        try:
            response = self.client.chat.completions.create(
                model=self.default_model,
                messages=self.create_prompt(prompt),
                temperature=0.8,
                max_tokens=450,
            )

            assistant_text = response.choices[0].message.content.strip()
            self.memory.add_message("assistant", assistant_text)

            return assistant_text

        except Exception as e:
            error = f"OpenRouter error: {e}"
            self.memory.add_message("assistant", error)
            return error

    def async_query(self, prompt: str, callback):
        thread = threading.Thread(
            target=self._threaded_query,
            args=(prompt, callback),
            daemon=True,
        )
        thread.start()

    def _threaded_query(self, prompt: str, callback):
        response = self.query(prompt)
        callback(response)