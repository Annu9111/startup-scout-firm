"""Test which Gemini models your key can use right now.

Run from the project folder with the venv active:
    python check_models.py

It sends one tiny question to each model and prints OK or the error.
Use a model that prints OK for GEMINI_MODEL and GEMINI_FALLBACK_MODEL.
"""
import os

import httpx
from dotenv import load_dotenv

load_dotenv()
KEY = os.getenv("GEMINI_API_KEY")
if not KEY:
    raise SystemExit("GEMINI_API_KEY is missing in .env")

CANDIDATES = [
    "gemini-2.5-flash",
    "gemini-flash-lite-latest",
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash-lite",
    "gemini-flash-latest",
]

for model in CANDIDATES:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    try:
        r = httpx.post(
            url,
            headers={"x-goog-api-key": KEY, "Content-Type": "application/json"},
            json={"contents": [{"parts": [{"text": "Reply with the single word OK."}]}]},
            timeout=60,
        )
        if r.status_code == 200:
            print(f"OK        {model}")
        else:
            print(f"{r.status_code}       {model}  {r.text[:110].replace(chr(10), ' ')}")
    except Exception as e:
        print(f"ERROR     {model}  {type(e).__name__}")