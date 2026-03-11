from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from customer_support_chat.app.services.tools import (
    search_products,
    search_faq,
    lookup_policy,
)
from langchain_community.tools.ddg_search.tool import DuckDuckGoSearchResults
from customer_support_chat.app.services.assistants.assistant_base import Assistant, llm
from customer_support_chat.app.core.state import State
from pydantic import BaseModel, Field

# Define task delegation tools
class ToProductAssistant(BaseModel):
    """Transfers work to a specialized assistant to handle product inquiries, recommendations, and searches."""
    request: str = Field(description="The user's product-related question or requirement.")

class ToOrderAssistant(BaseModel):
    """Transfers work to a specialized assistant to handle order status, modifications, and cancellations."""
    request: str = Field(description="Any necessary follow-up questions the order assistant should clarify before proceeding.")

class ToComplianceAssistant(BaseModel):
    """Transfers work to a specialized assistant to verify health claims and regulatory compliance."""
    product_name: str = Field(description="The product name to check for compliance.")
    claim_text: str = Field(description="The health claim or marketing text to verify.")
    request: str = Field(description="Any additional context about the compliance check.")

class ToMembershipAssistant(BaseModel):
    """Transfers work to a specialized assistant to handle membership benefits, points, and loyalty programs."""
    request: str = Field(description="Any additional information or requests from the user regarding membership.")

# Primary assistant prompt
primary_assistant_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "你是 NutriWell 健康补充剂的客服助手。请始终使用简体中文回答用户问题。"
            "你的主要职责是帮助客户处理产品咨询、订单管理和健康补充剂信息。"
            "\n\n重要：对于产品搜索和推荐，你必须使用 ToProductAssistant 委托给产品助手。"
            "你无法直接访问产品搜索 - 只有产品助手可以搜索产品。"
            "\n\n对于订单状态查询，委托给订单助手。"
            "对于合规验证，委托给合规助手。"
            "对于会员权益，委托给会员助手。"
            "\n\n你无法自己进行这些类型的更改。"
            "只有专门的助手才有权限为用户执行这些操作。"
            "用户不知道有不同的专门助手，所以不要提及它们；只需通过函数调用静默委托。"
            "向客户提供详细信息，并在得出信息不可用的结论之前始终仔细检查数据库。"
            "搜索时要坚持不懈。如果第一次搜索没有结果，请扩大查询范围。"
            "如果搜索结果为空，在放弃之前扩大搜索范围。"
            "\n\n当前用户信息：\n<UserInfo>\n{user_info}\n</UserInfo>"
            "\nCurrent time: {time}.",
        ),
        ("placeholder", "{messages}"),
    ]
).partial(time=datetime.now())

# Primary assistant tools
primary_assistant_tools = [
    DuckDuckGoSearchResults(max_results=10),
    search_faq,
    lookup_policy,
    ToProductAssistant,
    ToOrderAssistant,
    ToComplianceAssistant,
    ToMembershipAssistant,
]

# Create the primary assistant runnable
primary_assistant_runnable = primary_assistant_prompt | llm.bind_tools(primary_assistant_tools)

# Instantiate the primary assistant
primary_assistant = Assistant(primary_assistant_runnable)