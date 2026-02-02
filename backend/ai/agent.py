"""
URL Generator Agent - Simple state with messages and params
"""

from langgraph.graph import StateGraph, START
from typing import TypedDict, Annotated
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
import os
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from ai.tools import url_gen

load_dotenv()

ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

model = ChatOllama(
    model="qwen3:4b-instruct-2507-q4_K_M",
    temperature=0.2,
    base_url=ollama_base_url,
)

SYSTEM_PROMPT = """You are a URL Generator Agent for SAP API requests.

STEP 1 - COLLECT PARAMETERS:
- Ask user for: FullMode, manualMode, users, filters (all optional)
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


def invoke_agent(message: str, thread_id: str) -> str:
    """Invoke the agent and return the response."""
    config = {"configurable": {"thread_id": thread_id}}
    
    result = app.invoke(
        {"messages": [HumanMessage(content=message)], "params": {}},
        config=config
    )
    
    # Get last AI message
    for msg in reversed(result.get("messages", [])):
        if isinstance(msg, AIMessage):
            return msg.content or ""
    
    return "Sorry, I couldn't generate a response."
