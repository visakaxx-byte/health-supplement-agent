"""Simple CLI to test the health supplement agent."""
import sys
sys.path.insert(0, '/Users/mac/Desktop/health-supplement-agent')

from customer_support_chat.app.graph import multi_agentic_graph
from langchain_core.messages import HumanMessage

def test_agent(query: str, user_id: int = 1):
    """Test the agent with a query."""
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
                print(f"\n[{node_name}]")
                if "messages" in node_output:
                    for msg in node_output["messages"]:
                        if hasattr(msg, "content") and msg.content:
                            print(f"  {msg.content[:200]}...")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # Test 1: Product search
    test_agent("I'm looking for supplements to support heart health")

    # Test 2: Order status
    # test_agent("What's the status of my recent orders?")

    # Test 3: Compliance check
    # test_agent("Can I say that Omega-3 cures heart disease in my marketing?")

    # Test 4: Membership points
    # test_agent("How many membership points do I have?")
