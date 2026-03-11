"""Interactive demo of the health supplement customer support agent."""
import sys
sys.path.insert(0, '/Users/mac/Desktop/health-supplement-agent')

from customer_support_chat.app.graph import multi_agentic_graph
from langchain_core.messages import HumanMessage

def print_separator():
    print("\n" + "=" * 80 + "\n")

def demo():
    """Run interactive demo."""
    print_separator()
    print("🏥 NutriWell Health Supplements - Customer Support Agent")
    print_separator()

    print("Welcome! I can help you with:")
    print("  • Product search and recommendations")
    print("  • Order status and management")
    print("  • FAQ and policy questions")
    print("  • Membership benefits")
    print("\nType 'quit' to exit\n")

    thread_id = "demo_session_1"
    config = {"configurable": {"thread_id": thread_id}}

    while True:
        try:
            user_input = input("You: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\nThank you for using NutriWell Customer Support! 👋\n")
                break

            # Invoke the agent
            result = multi_agentic_graph.invoke(
                {"messages": [HumanMessage(content=user_input)]},
                config
            )

            # Get the final response
            final_message = result["messages"][-1]
            print(f"\nAssistant: {final_message.content}\n")

        except KeyboardInterrupt:
            print("\n\nSession interrupted. Goodbye! 👋\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    demo()
