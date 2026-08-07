"""
Central configuration: loads env vars and builds the Gemini client.
Keeping this in one place means every agent uses the same model/client setup.
"""
import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

# You can override this via AGENT_MODEL in your .env file.
# gemini-3.6-flash is Google's current stable default (GA as of July 2026).
# Note: the older gemini-2.5-* family is being shut down Oct 16, 2026 — don't
# pin to those for anything long-lived.
MODEL = os.environ.get("AGENT_MODEL", "gemini-3.6-flash")


def get_client() -> genai.Client:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY not set. Copy .env.example to .env and add your key. "
            "Get a key at https://aistudio.google.com/apikey"
        )
    return genai.Client(api_key=api_key)
