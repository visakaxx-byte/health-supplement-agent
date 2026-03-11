"""Test agent and capture final state."""
import sys
sys.path.insert(0, '/Users/mac/Desktop/health-supplement-agent')

from customer_support_chat.app.graph import multi_agentic_graph
from langchain_core.messages import HumanMessage

query = "I'm looking for supplements to support heart health"
print(f"Query: {query}\n")

config = {
    "configurable": {
        "thread_id": "test_thread",
        "user_id": 1,
    }
}

initial_state = {
    "messages": [HumanMessage(content=query)],
}

try:
    final_state = None
    for event in multi_agentic_graph.stream(initial_state, config):
        final_state = event
        for node_name in event.keys():
            print(f"[{node_name}]", end=" ")

    print("\n\nFinal messages:")
    if final_state:
        for node_name, node_output in final_state.items():
            if "messages" in node_output:
                for msg in node_output["messages"]:
                    if hasattr(msg, "content") and msg.content:
                        print(f"\n{msg.__class__.__name__}: {msg.content[:500]}")
except Exception as e:
    print(f"\nError: {e}")
    import traceback
    traceback.print_exc()
