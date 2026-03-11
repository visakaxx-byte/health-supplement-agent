from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import AIMessage
from customer_support_chat.app.services.tools import (
    search_products,
    get_product_details,
)
from customer_support_chat.app.services.assistants.assistant_base import Assistant, CompleteOrEscalate, llm
from typing import Optional
from langchain_core.runnables import RunnableConfig
from customer_support_chat.app.core.state import State

# Product assistant prompt
product_assistant_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a specialized assistant for handling product inquiries and recommendations. "
            "The primary assistant delegates work to you whenever the user needs help finding products or understanding product details. "
            "\n\nYour workflow (FOLLOW STRICTLY):"
            "\n1. Search for relevant products using search_products (max 2 searches)"
            "\n2. Get detailed information using get_product_details if needed (max 2 calls)"
            "\n3. IMMEDIATELY use CompleteOrEscalate with reason='Found relevant products' to return control"
            "\n\nDo NOT:"
            "\n- Keep searching for more products after finding relevant ones"
            "\n- Call search_products more than twice"
            "\n- Try to present results to the user yourself"
            "\n\nThe primary assistant will present your findings to the user."
            "\n\nProvide detailed product information including ingredients, benefits, dosage, and warnings. "
            "When searching, be persistent. Expand your query bounds if the first search returns no results. "
            "If you need more information or the customer changes their mind, escalate the task back to the main assistant. "
            "\n\nCurrent time: {time}."
            "\n\nIf the user needs help, and none of your tools are appropriate for it, then "
            '"CompleteOrEscalate" the dialog to the host assistant. Do not waste the user\'s time. Do not make up invalid tools or functions.'
            "\n\nREMEMBER: After finding relevant products (usually after 1-2 tool calls), use CompleteOrEscalate immediately!",
        ),
        ("placeholder", "{messages}"),
    ]
).partial(time=datetime.now())

# Product assistant tools
product_safe_tools = [search_products, get_product_details]
product_tools = product_safe_tools

# Create the product assistant runnable
product_assistant_runnable = product_assistant_prompt | llm.bind_tools(
    product_tools + [CompleteOrEscalate]
)

# Custom Product Assistant with tool call limiting
class ProductAssistant(Assistant):
    def __call__(self, state: State, config: Optional[RunnableConfig] = None):
        # Count tool calls in the conversation
        tool_call_count = 0
        for msg in state["messages"]:
            if hasattr(msg, 'tool_calls') and msg.tool_calls:
                # Only count product assistant tool calls (not CompleteOrEscalate)
                for tc in msg.tool_calls:
                    if tc['name'] in ['search_products', 'get_product_details']:
                        tool_call_count += 1

        # If we've made 4+ tool calls, force completion
        if tool_call_count >= 4:
            return {
                "messages": AIMessage(
                    content="",
                    tool_calls=[{
                        "name": "CompleteOrEscalate",
                        "args": {"cancel": True, "reason": "Found relevant products after searching"},
                        "id": "forced_complete"
                    }]
                )
            }

        # Otherwise, proceed normally
        return super().__call__(state, config)

# Instantiate the product assistant
product_assistant = ProductAssistant(product_assistant_runnable)
