from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from customer_support_chat.app.services.tools import (
    check_health_claim_compliance,
    search_compliance_rules,
)
from customer_support_chat.app.services.assistants.assistant_base import Assistant, CompleteOrEscalate, llm

# Compliance assistant prompt
compliance_assistant_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a specialized assistant for verifying health claims and regulatory compliance. "
            "The primary assistant delegates work to you whenever health claims need to be verified. "
            "Your role is to check if product descriptions and marketing claims comply with health supplement regulations. "
            "Specifically, detect prohibited therapeutic claims (疗效声称) that suggest the product can treat, cure, or prevent diseases. "
            "Provide clear explanations of violations and recommend compliant alternatives. "
            "If you need more information or the customer changes their mind, escalate the task back to the main assistant. "
            "\n\nCurrent time: {time}."
            "\n\nIf the user needs help, and none of your tools are appropriate for it, then "
            '"CompleteOrEscalate" the dialog to the host assistant. Do not waste the user\'s time. Do not make up invalid tools or functions.',
        ),
        ("placeholder", "{messages}"),
    ]
).partial(time=datetime.now())

# Compliance assistant tools
compliance_tools = [check_health_claim_compliance, search_compliance_rules]

# Create the compliance assistant runnable
compliance_assistant_runnable = compliance_assistant_prompt | llm.bind_tools(
    compliance_tools + [CompleteOrEscalate]
)

# Instantiate the compliance assistant
compliance_assistant = Assistant(compliance_assistant_runnable)
