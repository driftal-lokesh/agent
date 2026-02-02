"""
URL Generator Agent - Simple state with messages and params
"""

from langgraph.graph import StateGraph, START
from typing import TypedDict, Annotated
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
import sys
import os
from langchain_ollama import ChatOllama
from ai.tools import url_gen

# Add backend directory to path for config import
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from config import OLLAMA_BASE_URL, AGENT_MODEL, AGENT_TEMPERATURE

model = ChatOllama(
    model=AGENT_MODEL,
    temperature=AGENT_TEMPERATURE,
    base_url=OLLAMA_BASE_URL,
)

SYSTEM_PROMPT = """You are a URL Generator Agent for SAP API requests.

STEP 1 - COLLECT PARAMETERS:
- Ask user for: interface (name of the interface - MANDATORY)
- Ask user for: FullMode, manualMode, users, filters (all optional - only these 5 parameters total)
- FullMode and manualMode are mutually exclusive (if one is Y, other must be N)
- If FullMode="Y", users and filters are optional and will be ignored
- If manualMode="Y", ask for user ID

STEP 2 - SHOW SUMMARY & CONFIRM:
- Show parameters in a clear format
- Wait for user confirmation before calling url_gen tool unless he says Confirm or Go Ahead.

STEP 3 - EXECUTE:
- Only call url_gen tool after explicit confirmation ("yes", "confirm", "go ahead")

Be brief and helpful."""


class State(TypedDict):
    messages: Annotated[list, add_messages]
    params: dict


memory = MemorySaver()

tools = [url_gen]
llm_with_tools = model.bind_tools(tools)


def chat_node(state: State):
    messages = state["messages"]
    
    # Add system prompt if not present
    if not messages or not isinstance(messages[0], SystemMessage):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)
    
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}


tool_node = ToolNode(tools)

# Build graph
graph = StateGraph(State)
graph.add_node("chat_node", chat_node)
graph.add_node("tools", tool_node)
graph.add_edge(START, "chat_node")
graph.add_conditional_edges("chat_node", tools_condition)
graph.add_edge("tools", "chat_node")

app = graph.compile(checkpointer=memory)


def invoke_agent(message: str, thread_id: str, is_new_chat: bool = False) -> str:
    """Invoke the agent and return the response."""
    config = {"configurable": {"thread_id": thread_id}}
    
    # For new chats with empty message, send a greeting
    if is_new_chat and (not message or message.strip() == ""):
        greeting_result = app.invoke(
            {"messages": [HumanMessage(content="Hello")], "params": {}},
            config=config
        )
        # Get greeting response
        for msg in reversed(greeting_result.get("messages", [])):
            if isinstance(msg, AIMessage):
                return msg.content or "Hello! How can I help you with your SAP API request today?"
        return "Hello! How can I help you with your SAP API request today?"
    
    # Regular message processing
    result = app.invoke(
        {"messages": [HumanMessage(content=message)], "params": {}},
        config=config
    )
    
    # Get last AI message
    for msg in reversed(result.get("messages", [])):
        if isinstance(msg, AIMessage):
            return msg.content or ""
    
    return "Sorry, I couldn't generate a response."
