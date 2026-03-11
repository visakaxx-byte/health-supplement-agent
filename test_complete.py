"""Test CompleteOrEscalate tool."""
import sys
sys.path.insert(0, '/Users/mac/Desktop/health-supplement-agent')

from customer_support_chat.app.services.assistants.product_assistant import product_assistant_runnable
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

# Simulate a conversation where product assistant should complete
messages = [
    HumanMessage(content="I'm looking for heart health supplements"),
    AIMessage(content="Let me search for you", tool_calls=[
        {"name": "search_products", "args": {"query": "heart health"}, "id": "call_1"}
    ]),
    ToolMessage(content='[{"product_id": 1, "name": "Omega-3"}]', tool_call_id="call_1"),
]

state = {"messages": messages}

try:
    result = product_assistant_runnable.invoke(state)
    print(f"Result type: {type(result)}")
    print(f"Has tool_calls: {hasattr(result, 'tool_calls')}")
    if hasattr(result, 'tool_calls') and result.tool_calls:
        print(f"Tool calls: {[tc['name'] for tc in result.tool_calls]}")
    if hasattr(result, 'content'):
        print(f"Content: {result.content[:200]}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
