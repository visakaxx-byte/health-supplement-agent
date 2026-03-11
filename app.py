"""Gradio UI for Health Supplement Customer Support Agent."""
import uuid
import gradio as gr
from langchain_core.messages import HumanMessage
from customer_support_chat.app.graph import multi_agentic_graph

# Thread ID for conversation persistence
THREAD_ID = str(uuid.uuid4())

def chat(message, history):
    """Chat with the agent."""
    config = {"configurable": {"thread_id": THREAD_ID}}
    input_state = {"messages": [HumanMessage(content=message)]}

    # Get response from graph
    full_response = ""
    for event in multi_agentic_graph.stream(input_state, config, stream_mode="values"):
        if "messages" in event and event["messages"]:
            last_msg = event["messages"][-1]
            if hasattr(last_msg, "content") and last_msg.content and last_msg.type == "ai":
                full_response = last_msg.content
                yield full_response

# Create Gradio interface
demo = gr.ChatInterface(
    fn=chat,
    title="🏥 NutriWell Health Supplements - Customer Support",
    description="Ask me about products, orders, compliance, membership, or FAQs!",
    examples=[
        "I need supplements for better sleep quality",
        "What is your return policy?",
        "Check my order status for order #12345",
        "What are the benefits of Omega-3?",
        "How do I earn loyalty points?",
    ],
    theme=gr.themes.Soft(),
)

if __name__ == "__main__":
    import os
    print("Starting Gradio UI...")

    # Support both local and server deployment
    server_name = os.getenv("GRADIO_SERVER_NAME", "0.0.0.0")
    server_port = int(os.getenv("GRADIO_SERVER_PORT", "7860"))
    share = os.getenv("GRADIO_SHARE", "true").lower() == "true"

    demo.launch(
        server_name=server_name,
        server_port=server_port,
        share=share,
        show_error=True,
    )
