from typing import Optional
from langchain_core.runnables import Runnable, RunnableConfig
from customer_support_chat.app.core.state import State
from pydantic import BaseModel
from customer_support_chat.app.core.settings import get_settings
from langchain_openai import ChatOpenAI

settings = get_settings()

# Initialize the language model (shared among assistants)
# Using DeepSeek API with OpenAI-compatible interface
llm = ChatOpenAI(
    model=settings.DEEPSEEK_MODEL,
    openai_api_key=settings.DEEPSEEK_API_KEY,
    openai_api_base=settings.DEEPSEEK_BASE_URL,
    temperature=0.3,
)

class Assistant:
    def __init__(self, runnable: Runnable):
        self.runnable = runnable

    def __call__(self, state: State, config: Optional[RunnableConfig] = None):
        while True:
            result = self.runnable.invoke(state, config)

            if not result.tool_calls and (
                not result.content
                or isinstance(result.content, list)
                and not result.content[0].get("text")
            ):
                messages = state["messages"] + [("user", "Respond with a real output.")]
                state = {**state, "messages": messages}
            else:
                break
        return {"messages": result}

# Define the CompleteOrEscalate tool
class CompleteOrEscalate(BaseModel):
    """REQUIRED: Use this tool when you have completed your task or need to escalate to the main assistant.

    You MUST call this tool in these situations:
    1. After finding relevant products/information for the user
    2. When you have answered the user's question
    3. When the task is outside your scope
    4. After 2-3 tool calls to avoid infinite loops

    The main assistant will present your findings to the user."""
    cancel: bool = True
    reason: str