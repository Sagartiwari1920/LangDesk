from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, AIMessageChunk, BaseMessage, HumanMessage
from langchain_ollama import ChatOllama
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages  # Reducer function
import sqlite3 #for making sqlite database

llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0.2,
)


class ChatState(TypedDict):
    # BaseMessage is the parent class of human, AI, and system messages;
    # list[BaseMessage] holds all three, and add_messages appends incoming messages.
    messages: Annotated[list[BaseMessage], add_messages]


# chat_node: take user query -> send to LLM -> store the query and response in state
def chat_node(state: ChatState):
    messages = state["messages"]
    response = llm.invoke(messages).content
    return {
        "messages": [AIMessage(content=response)],
    }
#make the database
conn=sqlite3.connect(database='chatbot.db',check_same_thread=False)  #this databasee is made in our project directory,and give a connection

#checkpointer 
checkpointer = SqliteSaver(conn=conn)

graph = StateGraph(ChatState)
graph.add_node("chat_node", chat_node)
graph.add_edge(START, "chat_node")
graph.add_edge("chat_node", END)

chatbot = graph.compile(checkpointer=checkpointer) 

# a untility function to extract all the unique existing thread_ids 

def retreive_all_threads():
    all_threads=set()
    for checkpoint in checkpointer.list(None) : 
        all_threads.add(checkpoint.config['configurable']['thread_id'])

    return list(all_threads)


    


