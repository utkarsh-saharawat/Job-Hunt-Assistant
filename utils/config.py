import os
from dotenv import load_dotenv

load_dotenv()

USAJOBS_API_KEY = os.getenv("USAJOBS_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")  # no longer used by the agents, kept for reference
GROQ_API_KEY = os.getenv("GROQ_API_KEY")