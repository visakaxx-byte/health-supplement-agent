"""Streamlit UI for Health Supplement Customer Support Agent."""
import uuid
import streamlit as st
from langchain_core.messages import HumanMessage, SystemMessage
from customer_support_chat.app.graph import multi_agentic_graph

# Page config
st.set_page_config(
    page_title="NutriWell 客户支持",
    page_icon="🏥",
    layout="centered"
)

# Title
st.title("🏥 NutriWell 健康补充剂")
st.subheader("智能客服助手")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("询问产品、订单、合规、会员或常见问题！"):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get agent response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""

        config = {"configurable": {"thread_id": st.session_state.thread_id}}
        # Add system message to enforce Chinese output
        input_state = {
            "messages": [
                SystemMessage(content="你是 NutriWell 健康补充剂的客服助手。请始终使用简体中文回答用户问题。"),
                HumanMessage(content=prompt)
            ]
        }

        try:
            for event in multi_agentic_graph.stream(input_state, config, stream_mode="values"):
                if "messages" in event and event["messages"]:
                    last_msg = event["messages"][-1]
                    if hasattr(last_msg, "content") and last_msg.content and last_msg.type == "ai":
                        full_response = last_msg.content
                        message_placeholder.markdown(full_response + "▌")

            message_placeholder.markdown(full_response)
        except Exception as e:
            error_msg = f"错误：{str(e)}"
            message_placeholder.error(error_msg)
            full_response = error_msg

    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": full_response})

# Sidebar with examples
with st.sidebar:
    st.markdown("### 💡 示例问题")
    examples = [
        "我需要改善睡眠质量的补充剂",
        "你们的退货政策是什么？",
        "查询订单 #12345 的状态",
        "Omega-3 有什么好处？",
        "如何获得会员积分？",
    ]
    for example in examples:
        if st.button(example, key=example):
            st.session_state.messages.append({"role": "user", "content": example})
            st.rerun()

    st.markdown("---")
    if st.button("🗑️ 清空对话"):
        st.session_state.messages = []
        st.session_state.thread_id = str(uuid.uuid4())
        st.rerun()
