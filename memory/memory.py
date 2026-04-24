# Chat history
chat_history = []

# User preferences
user_preferences = {
    "budget": None  # can be "budget", "luxury", etc.
}

def add_message(role: str, content: str):
    chat_history.append({"role": role, "content": content})

def get_history():
    return chat_history

def set_preference(key: str, value: str):
    user_preferences[key] = value

def get_preferences():
    return user_preferences