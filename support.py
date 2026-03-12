from .graph import create_chat_graph
from dotenv import load_dotenv
import json
from langgraph.checkpoint.mongodb import MongoDBSaver
from langgraph.types import Command

load_dotenv()

MONGODB_URI = "mongodb://admin:admin@localhost:27017"
config = {"configurable": {"thread_id": "1"}}

def init():
    with MongoDBSaver.from_conn_string(MONGODB_URI) as checkpointer:
        graph_with_mongo = create_chat_graph(checkpointer=checkpointer)

        state = graph_with_mongo.get_state(config=config)

        state.values["messages"][-1].pretty_print()

        last_messages = state.values["messages"][-1]
        tool_calls = last_messages.additional_kwargs.get("tool_calls", [])

        user_query = None

        for call in tool_calls:
            args = call.get("function", {}).get("arguments", "{}")

            try:
                args_dict = json.loads(args)
                user_query = args_dict.get("query")

            except json.JSONDecodeError:
                print("Failed to decode function arguments")

        print("user is trying to ask:", user_query)

        ans = input("Resolution: ")

        resume_command = Command(resume={"data": ans})

        for event in graph_with_mongo.stream(resume_command, config, stream_mode="values"):
            if "messages" in event:
                event["messages"][-1].pretty_print()