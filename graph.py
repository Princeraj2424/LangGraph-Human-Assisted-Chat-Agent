from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, START, END
from langchain_core.tools import tool
from langgraph.types import interrupt

@tool()
def human_assistance_tool(query: str):
    """Request assistance from a human."""
    human_response = interrupt({"query": query})
    return human_response["data"]

tools = [human_assistance_tool]
llm = ChatOllama(model="llama2", base_url="http://localhost:11434", tools=tools)
llm_with_tools = llm.bind_tools(tools = tools)


llm = ChatOllama(model="llama2", base_url="http://localhost:11434")

class State(TypedDict):
    messages: Annotated[list, add_messages]

def chatbot(state: State):
    response = llm_with_tools.invoke(state["messages"])
    return {"messages": [response]}

graph_builder = StateGraph(State)

graph_builder.add_node("chatbot", chatbot)

graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", END)

# graph without memory
graph = graph_builder.compile()

# graph with memory
def create_chat_graph(checkpointer):
    return graph_builder.compile(checkpointer=checkpointer)