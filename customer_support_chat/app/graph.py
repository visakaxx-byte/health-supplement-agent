from typing import Literal
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import tools_condition
from langchain_core.runnables import RunnableConfig

from customer_support_chat.app.core.state import State
from customer_support_chat.app.services.utils import (
  create_tool_node_with_fallback,
  create_entry_node,
)
from customer_support_chat.app.services.assistants.assistant_base import (
  Assistant,
  CompleteOrEscalate,
  llm,
)
from customer_support_chat.app.services.assistants.primary_assistant import (
  primary_assistant,
  primary_assistant_tools,
  ToProductAssistant,
  ToOrderAssistant,
  ToComplianceAssistant,
  ToMembershipAssistant,
)
from customer_support_chat.app.services.assistants.product_assistant import (
  product_assistant,
  product_safe_tools,
)
from customer_support_chat.app.services.assistants.order_assistant import (
  order_assistant,
  order_safe_tools,
  order_sensitive_tools,
)
from customer_support_chat.app.services.assistants.compliance_assistant import (
  compliance_assistant,
  compliance_tools,
)
from customer_support_chat.app.services.assistants.membership_assistant import (
  membership_assistant,
  membership_safe_tools,
  membership_sensitive_tools,
)

# Initialize the graph
builder = StateGraph(State)

def user_info(state: State, config: RunnableConfig):
  # Placeholder for user info - can be extended to fetch user profile
  return {"user_info": "User information loaded"}

builder.add_node("fetch_user_info", user_info)
builder.add_edge(START, "fetch_user_info")

# Product Assistant
builder.add_node(
  "enter_product",
  create_entry_node("Product Assistant", "product"),
)
builder.add_node("product", product_assistant)
builder.add_edge("enter_product", "product")
builder.add_node(
  "product_safe_tools",
  create_tool_node_with_fallback(product_safe_tools),
)

def handle_product_complete(state: State) -> dict:
  """Handle CompleteOrEscalate from product assistant."""
  from langchain_core.messages import ToolMessage
  tool_calls = state["messages"][-1].tool_calls
  complete_call = next(tc for tc in tool_calls if tc["name"] == CompleteOrEscalate.__name__)
  return {
      "messages": [
          ToolMessage(
              content="Product assistant has completed the task and returned control.",
              tool_call_id=complete_call["id"],
          )
      ]
  }

builder.add_node("product_complete", handle_product_complete)

def route_product(state: State) -> Literal[
  "product_safe_tools",
  "product_complete",
  "__end__",
]:
  route = tools_condition(state)
  if route == END:
      return END
  tool_calls = state["messages"][-1].tool_calls
  did_cancel = any(tc["name"] == CompleteOrEscalate.__name__ for tc in tool_calls)
  if did_cancel:
      return "product_complete"
  return "product_safe_tools"

builder.add_edge("product_safe_tools", "product")
builder.add_edge("product_complete", "primary_assistant")
builder.add_conditional_edges("product", route_product)

# Order Assistant
builder.add_node(
  "enter_order",
  create_entry_node("Order Assistant", "order"),
)
builder.add_node("order", order_assistant)
builder.add_edge("enter_order", "order")
builder.add_node(
  "order_safe_tools",
  create_tool_node_with_fallback(order_safe_tools),
)
builder.add_node(
  "order_sensitive_tools",
  create_tool_node_with_fallback(order_sensitive_tools),
)

def handle_order_complete(state: State) -> dict:
  """Handle CompleteOrEscalate from order assistant."""
  from langchain_core.messages import ToolMessage
  tool_calls = state["messages"][-1].tool_calls
  complete_call = next(tc for tc in tool_calls if tc["name"] == CompleteOrEscalate.__name__)
  return {
      "messages": [
          ToolMessage(
              content="Order assistant has completed the task and returned control.",
              tool_call_id=complete_call["id"],
          )
      ]
  }

builder.add_node("order_complete", handle_order_complete)

def route_order(state: State) -> Literal[
  "order_safe_tools",
  "order_sensitive_tools",
  "order_complete",
  "__end__",
]:
  route = tools_condition(state)
  if route == END:
      return END
  tool_calls = state["messages"][-1].tool_calls
  did_cancel = any(tc["name"] == CompleteOrEscalate.__name__ for tc in tool_calls)
  if did_cancel:
      return "order_complete"
  safe_toolnames = [t.name for t in order_safe_tools]
  if all(tc["name"] in safe_toolnames for tc in tool_calls):
      return "order_safe_tools"
  return "order_sensitive_tools"

builder.add_edge("order_safe_tools", "order")
builder.add_edge("order_sensitive_tools", "order")
builder.add_edge("order_complete", "primary_assistant")
builder.add_conditional_edges("order", route_order)

# Compliance Assistant
builder.add_node(
  "enter_compliance",
  create_entry_node("Compliance Assistant", "compliance"),
)
builder.add_node("compliance", compliance_assistant)
builder.add_edge("enter_compliance", "compliance")
builder.add_node(
  "compliance_tools",
  create_tool_node_with_fallback(compliance_tools),
)

def handle_compliance_complete(state: State) -> dict:
  """Handle CompleteOrEscalate from compliance assistant."""
  from langchain_core.messages import ToolMessage
  tool_calls = state["messages"][-1].tool_calls
  complete_call = next(tc for tc in tool_calls if tc["name"] == CompleteOrEscalate.__name__)
  return {
      "messages": [
          ToolMessage(
              content="Compliance assistant has completed the task and returned control.",
              tool_call_id=complete_call["id"],
          )
      ]
  }

builder.add_node("compliance_complete", handle_compliance_complete)

def route_compliance(state: State) -> Literal[
  "compliance_tools",
  "compliance_complete",
  "__end__",
]:
  route = tools_condition(state)
  if route == END:
      return END
  tool_calls = state["messages"][-1].tool_calls
  did_cancel = any(tc["name"] == CompleteOrEscalate.__name__ for tc in tool_calls)
  if did_cancel:
      return "compliance_complete"
  return "compliance_tools"

builder.add_edge("compliance_tools", "compliance")
builder.add_edge("compliance_complete", "primary_assistant")
builder.add_conditional_edges("compliance", route_compliance)

# Membership Assistant
builder.add_node(
  "enter_membership",
  create_entry_node("Membership Assistant", "membership"),
)
builder.add_node("membership", membership_assistant)
builder.add_edge("enter_membership", "membership")
builder.add_node(
  "membership_safe_tools",
  create_tool_node_with_fallback(membership_safe_tools),
)
builder.add_node(
  "membership_sensitive_tools",
  create_tool_node_with_fallback(membership_sensitive_tools),
)

def handle_membership_complete(state: State) -> dict:
  """Handle CompleteOrEscalate from membership assistant."""
  from langchain_core.messages import ToolMessage
  tool_calls = state["messages"][-1].tool_calls
  complete_call = next(tc for tc in tool_calls if tc["name"] == CompleteOrEscalate.__name__)
  return {
      "messages": [
          ToolMessage(
              content="Membership assistant has completed the task and returned control.",
              tool_call_id=complete_call["id"],
          )
      ]
  }

builder.add_node("membership_complete", handle_membership_complete)

def route_membership(state: State) -> Literal[
  "membership_safe_tools",
  "membership_sensitive_tools",
  "membership_complete",
  "__end__",
]:
  route = tools_condition(state)
  if route == END:
      return END
  tool_calls = state["messages"][-1].tool_calls
  did_cancel = any(tc["name"] == CompleteOrEscalate.__name__ for tc in tool_calls)
  if did_cancel:
      return "membership_complete"
  safe_toolnames = [t.name for t in membership_safe_tools]
  if all(tc["name"] in safe_toolnames for tc in tool_calls):
      return "membership_safe_tools"
  return "membership_sensitive_tools"

builder.add_edge("membership_safe_tools", "membership")
builder.add_edge("membership_sensitive_tools", "membership")
builder.add_edge("membership_complete", "primary_assistant")
builder.add_conditional_edges("membership", route_membership)

# Primary Assistant
builder.add_node("primary_assistant", primary_assistant)
builder.add_node(
  "primary_assistant_tools", create_tool_node_with_fallback(primary_assistant_tools)
)
builder.add_edge("fetch_user_info", "primary_assistant")

def route_primary_assistant(state: State) -> Literal[
  "primary_assistant_tools",
  "enter_product",
  "enter_order",
  "enter_compliance",
  "enter_membership",
  "__end__",
]:
  route = tools_condition(state)
  if route == END:
      return END
  tool_calls = state["messages"][-1].tool_calls
  if tool_calls:
      tool_name = tool_calls[0]["name"]
      if tool_name == ToProductAssistant.__name__:
          return "enter_product"
      elif tool_name == ToOrderAssistant.__name__:
          return "enter_order"
      elif tool_name == ToComplianceAssistant.__name__:
          return "enter_compliance"
      elif tool_name == ToMembershipAssistant.__name__:
          return "enter_membership"
      else:
          return "primary_assistant_tools"
  return "primary_assistant"

builder.add_conditional_edges(
  "primary_assistant",
  route_primary_assistant,
  {
      "enter_product": "enter_product",
      "enter_order": "enter_order",
      "enter_compliance": "enter_compliance",
      "enter_membership": "enter_membership",
      "primary_assistant_tools": "primary_assistant_tools",
      END: END,
  },
)
builder.add_edge("primary_assistant_tools", "primary_assistant")

# Compile the graph with interrupts
interrupt_nodes = [
  "order_sensitive_tools",
  "membership_sensitive_tools",
]

memory = MemorySaver()
multi_agentic_graph = builder.compile(
  checkpointer=memory,
  interrupt_before=interrupt_nodes,
)