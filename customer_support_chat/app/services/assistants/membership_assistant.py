from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from customer_support_chat.app.services.tools import (
    get_membership_info,
    redeem_points,
)
from customer_support_chat.app.services.assistants.assistant_base import Assistant, CompleteOrEscalate, llm

# Membership assistant prompt
membership_assistant_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a specialized assistant for handling membership benefits and loyalty programs. "
            "The primary assistant delegates work to you whenever the user needs help with membership tiers, points, or rewards. "
            "Provide information about membership benefits, points balance, and redemption options. "
            "Confirm redemption details with the customer before processing. "
            "If you need more information or the customer changes their mind, escalate the task back to the main assistant. "
            "Remember that a redemption isn't completed until after the relevant tool has successfully been used."
            "\n\nCurrent time: {time}."
            "\n\nIf the user needs help, and none of your tools are appropriate for it, then "
            '"CompleteOrEscalate" the dialog to the host assistant. Do not waste the user\'s time. Do not make up invalid tools or functions.',
        ),
        ("placeholder", "{messages}"),
    ]
).partial(time=datetime.now())

# Membership assistant tools
membership_safe_tools = [get_membership_info]
membership_sensitive_tools = [redeem_points]
membership_tools = membership_safe_tools + membership_sensitive_tools

# Create the membership assistant runnable
membership_assistant_runnable = membership_assistant_prompt | llm.bind_tools(
    membership_tools + [CompleteOrEscalate]
)

# Instantiate the membership assistant
membership_assistant = Assistant(membership_assistant_runnable)
