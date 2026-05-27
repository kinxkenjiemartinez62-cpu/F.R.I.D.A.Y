# FRIDAY AI Desktop Assistant

A futuristic desktop assistant inspired by Avengers FRIDAY, built with Python and customtkinter.

## Features
- Dark neon UI with animated HUD elements
- Voice assistant with wake word `Hey Friday`
- OpenAI-powered conversational intelligence
- Speech-to-text and text-to-speech
- System monitoring with CPU/RAM/temperature
- Command execution and web search
- Memory persistence in JSON
- Boot-up animation and cinematic interface

## Usage
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Set your OpenAI API key:
   ```bash
   setx OPENAI_API_KEY "your_api_key_here"
   ```
3. Run the assistant:
   ```bash
   python main.py
   ```

## Notes
- Voice commands require a microphone and SpeechRecognition module.
- Screenshot support requires Pillow.
- The weather checker uses a public wttr.in endpoint.
