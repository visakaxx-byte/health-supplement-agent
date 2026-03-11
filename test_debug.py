"""Debug agent execution with detailed logging."""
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
    },
    "recursion_limit": 15,  # Limit recursion to prevent infinite loops
}

initial_state = {
    "messages": [HumanMessage(content=query)],
}

try:
    step_count = 0
    for event in multi_agentic_graph.stream(initial_state, config):
        step_count += 1
        print(f"\n--- Step {step_count} ---")
        for node_name, node_output in event.items():
            print(f"Node: {node_name}")
            if "messages" in node_output:
                messages = node_output["messages"]
                # Handle both single message and list of messages
                if not isinstance(messages, list):
                    messages = [messages]

                if messages:
                    last_msg = messages[-1]
                    msg_type = last_msg.__class__.__name__
                    print(f"  Message type: {msg_type}")
                    if hasattr(last_msg, 'content'):
                        content_preview = last_msg.content[:150] if last_msg.content else "(empty)"
                        print(f"  Content: {content_preview}")
                    if hasattr(last_msg, 'tool_calls') and last_msg.tool_calls:
                        print(f"  Tool calls: {[tc['name'] for tc in last_msg.tool_calls]}")
            if "dialog_state" in node_output:
                print(f"  Dialog state: {node_output['dialog_state']}")

        if step_count >= 20:
            print("\n!!! Stopping after 20 steps to prevent infinite loop !!!")
            break

except Exception as e:
    print(f"\nError: {e}")
    import traceback
    traceback.print_exc()
