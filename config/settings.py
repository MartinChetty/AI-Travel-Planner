from dotenv import load_dotenv
import os

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")

if not GROQ_API_KEY:
    raise ValueError(
        "Missing GROQ_API_KEY. Add it to your environment or .env file."
    )