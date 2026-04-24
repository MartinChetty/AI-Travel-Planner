from langgraph.graph import StateGraph, END
from typing import TypedDict
import re

from tools.hotel_tool import search_hotels
from agents.travel_agent import extract_city_llm, detect_preferences
from memory.memory import add_message, get_history, get_preferences

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from config.settings import GROQ_API_KEY, GROQ_MODEL

# -----------------------------
# LLM
# -----------------------------
llm = init_chat_model(
    GROQ_MODEL,
    model_provider="groq",
    api_key=GROQ_API_KEY
)

# -----------------------------
# State Definition
# -----------------------------
class AgentState(TypedDict):
    input: str
    output: str

# -----------------------------
# Node 1: Detect Preferences
# -----------------------------
def detect_pref_node(state: AgentState):
    detect_preferences(state["input"])
    return state

# -----------------------------
# Node 2: Decide & Act
# -----------------------------
def decide_node(state: AgentState):
    user_input = state["input"]
    history = get_history()

    add_message("user", user_input)

    # Tool condition: accept common accommodation terms, not just "hotel".
    hotel_keywords = (
        "hotel", "hotels", "stay", "stays", "accommodation", "accommodations",
        "resort", "resorts", "hostel", "hostels", "room", "rooms", "lodging"
    )
    is_hotel_query = any(re.search(rf"\b{kw}\b", user_input.lower()) for kw in hotel_keywords)

    if is_hotel_query:
        city = extract_city_llm(user_input, history)

        if not city:
            state["output"] = "Please specify a city for hotel suggestions (e.g., Hyderabad, Mumbai, Ooty)."
            return state

        result = search_hotels.invoke({"city": city})

        prefs = get_preferences()
        if prefs["budget"] == "budget":
            result += "\n Budget options applied."
        elif prefs["budget"] == "luxury":
            result += "\n Luxury options applied."

        add_message("ai", result)
        state["output"] = result
        return state

    # Otherwise LLM
    response = llm.invoke([HumanMessage(content=user_input)])
    full_response = response.content

    add_message("ai", full_response)
    state["output"] = full_response
    return state

# -----------------------------
# Build Graph
# -----------------------------
builder = StateGraph(AgentState)

builder.add_node("detect_pref", detect_pref_node)
builder.add_node("decide", decide_node)

builder.set_entry_point("detect_pref")
builder.add_edge("detect_pref", "decide")
builder.add_edge("decide", END)

graph = builder.compile()