from agents.graph_agent import graph

print("✈️ AI Travel Planner (LangGraph) Started\n")

while True:
    user_input = input("You: ")

    if user_input.lower() == "exit":
        break

    result = graph.invoke({"input": user_input})
    print("AI:", result["output"])