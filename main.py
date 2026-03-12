from graph import create_chat_graph
from langgraph.checkpoint.mongodb import MongoDBSaver

config = {
    "configurable": {
        "thread_id": "1"
    }
}

MONGODB_URI = "mongodb://admin:admin@localhost:27017"

def init():
    with MongoDBSaver.from_conn_string(MONGODB_URI) as checkpointer:
        graph = create_chat_graph(checkpointer)

        while True:
            user_input = input("> ")

            for event in graph.stream(
                {"messages": [{"role": "user", "content": user_input}]},
                config=config,
                stream_mode="values"
            ):
                if "messages" in event:
                    event["messages"][-1].pretty_print()

if __name__ == "__main__":
    init()