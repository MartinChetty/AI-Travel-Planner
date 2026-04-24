from agents.graph_agent import graph

queries = [
    "suggest stay options in mumbai",
    "need accommodation in ooty",
    "find hotels in hyderabad"
]

for q in queries:
    try:
        out = graph.invoke({"input": q}).get("output", "")
        first = out.splitlines()[0] if out else ""
    except Exception as e:
        first = f"ERROR: {e}"
    print(f"Q: {q}")
    print(f"A: {first}")
    print("---")
