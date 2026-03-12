from graph import graph
from langgraph.checkpoint.mongodb import MongoDBSaver

MONGODB_URI = "localhost:27017"
def init():
    while True:
        user_input = input(">")
        for event in graph.stream({"messages":[{"role":"user","content":user_input}]},stream_mode="events"):
            
            if "messages" in event:
                event["messages"][-1].pretty_print()
