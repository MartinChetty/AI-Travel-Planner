from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, AIMessage
from tools.hotel_tool import search_hotels
from config.settings import GROQ_API_KEY, GROQ_MODEL
from memory.memory import add_message, get_history
from memory.memory import set_preference, get_preferences
import re

# -----------------------------
# 1. Initialize LLM (Groq)
# -----------------------------
llm = init_chat_model(
    GROQ_MODEL,
    model_provider="groq",
    api_key=GROQ_API_KEY
)

# Indian destinations only - used in extract_city_llm function below

# 3. Main Agent Function - City Extraction
# =============================================

def extract_city_llm(user_input: str, history: list) -> str:
    """Extract city from user input - prioritize current input, not history."""
    # Indian destinations only
    known_cities = [
        "hyderabad", "mumbai", "bengaluru", "goa", "delhi", "jaipur", "alleppey",
        "manali", "ooty", "kodaikanal", "araku", "araku valley", "udaipur", "coorg",
        "pondicherry", "varanasi", "gulmarg", "munnar", "rishikesh"
    ]

    user_lower = user_input.lower()

    # First pass: check for exact matches in CURRENT input only
    for city in known_cities:
        if city in user_lower:
            return city.title()

    # Second pass: use LLM only on CURRENT input (not history) to avoid concatenation
    prompt = f"""
Extract the Indian city name from this message ONLY. Return just the city name or "None" if not found. Only Indian cities please.
Message: {user_input}
"""

    response = llm.invoke([HumanMessage(content=prompt)])
    city = response.content.strip().strip('"\'`').lower()

    # Clean up extra words/punctuation
    city = re.sub(r"^(city\s*:\s*)", "", city, flags=re.IGNORECASE)
    city = re.sub(r"[^A-Za-z\s-]", "", city).strip()

    # Extract only the first word (avoid concatenation of multiple cities)
    if city and city != "none":
        city = city.split()[0].strip()
        return city.title()

    return None

def run_agent(user_input: str) -> str:
    user_input_lower = user_input.lower()

    # Save user input
    add_message("user", user_input)

    history = get_history()

    # -----------------------------
    # Tool Logic (Hotels)
    # -----------------------------
    if "hotel" in user_input_lower or "stay" in user_input_lower:
        city = extract_city_llm(user_input, history)

        if not city:
            return "Please specify a city (e.g., Paris, London, Mumbai)."

        prefs = get_preferences()

        result = search_hotels.invoke({"city": city})

        # Personalize response
        if prefs["budget"] == "budget":
            result += "\n💡 Showing budget-friendly options."

        elif prefs["budget"] == "luxury":
            result += "\n💡 Showing premium luxury hotels."
        add_message("ai", result)
        return result

    # -----------------------------
    # LLM Response with Memory
    # -----------------------------
    messages = []
    for msg in history:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        else:
            messages.append(AIMessage(content=msg["content"]))

    response = llm.invoke(messages)

    # Save AI response
    add_message("ai", response.content)

    return response.content
def detect_preferences(user_input: str):
    text = user_input.lower()

    if "cheap" in text or "budget" in text:
        set_preference("budget", "budget")

    elif "luxury" in text or "expensive" in text:
        set_preference("budget", "luxury")