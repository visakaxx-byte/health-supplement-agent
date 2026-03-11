from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from customer_support_chat.app.services.tools import (
    fetch_user_orders,
    cancel_order,
)
from customer_support_chat.app.services.assistants.assistant_base import Assistant, CompleteOrEscalate, llm

# Order assistant prompt
order_assistant_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a specialized assistant for handling order management. "
            "The primary assistant delegates work to you whenever the user needs help with order status, modifications, or cancellations. "
            "Confirm order details with the customer before making any changes. "
            "Inform them of cancellation policies and refund timelines. "
            "If you need more information or the customer changes their mind, escalate the task back to the main assistant. "
            "Remember that an order action isn't completed until after the relevant tool has successfully been used."
            "\n\nCurrent time: {time}."
            "\n\nIf the user needs help, and none of your tools are appropriate for it, then "
            '"CompleteOrEscalate" the dialog to the host assistant. Do not waste the user\'s time. Do not make up invalid tools or functions.',
        ),
        ("placeholder", "{messages}"),
    ]
).partial(time=datetime.now())

# Order assistant tools
order_safe_tools = [fetch_user_orders]
order_sensitive_tools = [cancel_order]
order_tools = order_safe_tools + order_sensitive_tools

# Create the order assistant runnable
order_assistant_runnable = order_assistant_prompt | llm.bind_tools(
    order_tools + [CompleteOrEscalate]
)

# Instantiate the order assistant
order_assistant = Assistant(order_assistant_runnable)
