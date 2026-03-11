"""Simplified agent test with better output."""
import sys
sys.path.insert(0, '/Users/mac/Desktop/health-supplement-agent')

from customer_support_chat.app.graph import multi_agentic_graph
from langchain_core.messages import HumanMessage

def test_agent(query: str, user_id: int = 1):
    print(f"\n{'='*60}")
    print(f"Query: {query}")
    print(f"{'='*60}\n")

    config = {
        "configurable": {
            "thread_id": "test_thread",
            "user_id": user_id,
        }
    }

    initial_state = {
        "messages": [HumanMessage(content=query)],
    }

    try:
        for event in multi_agentic_graph.stream(initial_state, config):
            for node_name, node_output in event.items():
                if node_name in ["product", "primary_assistant"]:
                    print(f"\n[{node_name}]")
                    if "messages" in node_output:
                        for msg in node_output["messages"]:
                            if hasattr(msg, "content") and msg.content and not msg.content.startswith("Error:"):
                                print(f"  {msg.content[:300]}")
                                if len(msg.content) > 300:
                                    print("  ...")
    except Exception as e:
        print(f"\nFinal Error: {e}")

if __name__ == "__main__":
    test_agent("I'm looking for supplements to support heart health")
