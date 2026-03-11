"""Test complete multi-agent workflow."""
import sys
sys.path.insert(0, '/Users/mac/Desktop/health-supplement-agent')

from customer_support_chat.app.graph import multi_agentic_graph
from langchain_core.messages import HumanMessage

def test_product_query():
    """Test product search workflow."""
    print("=" * 80)
    print("TEST 1: Product Search Query")
    print("=" * 80)

    config = {"configurable": {"thread_id": "test_product_1"}}
    query = "I need supplements for better sleep quality"

    print(f"\nUser Query: {query}\n")

    result = multi_agentic_graph.invoke(
        {"messages": [HumanMessage(content=query)]},
        config
    )

    final_message = result["messages"][-1]
    print(f"Assistant Response:\n{final_message.content}\n")
    print("✓ Product search workflow completed successfully\n")

def test_faq_query():
    """Test FAQ search workflow."""
    print("=" * 80)
    print("TEST 2: FAQ Query")
    print("=" * 80)

    config = {"configurable": {"thread_id": "test_faq_1"}}
    query = "What is your return policy?"

    print(f"\nUser Query: {query}\n")

    result = multi_agentic_graph.invoke(
        {"messages": [HumanMessage(content=query)]},
        config
    )

    final_message = result["messages"][-1]
    print(f"Assistant Response:\n{final_message.content}\n")
    print("✓ FAQ query workflow completed successfully\n")

def test_general_query():
    """Test general health question."""
    print("=" * 80)
    print("TEST 3: General Health Question")
    print("=" * 80)

    config = {"configurable": {"thread_id": "test_general_1"}}
    query = "What vitamins are good for immune system?"

    print(f"\nUser Query: {query}\n")

    result = multi_agentic_graph.invoke(
        {"messages": [HumanMessage(content=query)]},
        config
    )

    final_message = result["messages"][-1]
    print(f"Assistant Response:\n{final_message.content}\n")
    print("✓ General query workflow completed successfully\n")

if __name__ == "__main__":
    try:
        test_product_query()
        test_faq_query()
        test_general_query()

        print("=" * 80)
        print("ALL TESTS PASSED ✓")
        print("=" * 80)

    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
