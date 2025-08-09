from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from typing import TypedDict, Literal, Annotated
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
from langgraph.graph.message import add_messages
# from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver 
import sqlite3
load_dotenv()


class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    
model= ChatGroq(
    model="llama3-70b-8192",
    temperature=0.5,
    max_tokens=1000,
    streaming=True
)

def chatNode(state: ChatState)->ChatState:
    messages= state['messages']
    response=model.invoke(messages)
    return {'messages': [response]}

# checkpoint=MemorySaver()

con=sqlite3.connect(database='chatbot-db',check_same_thread=False)
checkpointer=SqliteSaver(conn=con)

graph= StateGraph(ChatState)

graph.add_node('chat_node',chatNode)

graph.add_edge(START,'chat_node')
graph.add_edge('chat_node',END)

chatbot=graph.compile(checkpointer=checkpointer)

def getAllThreads():
    all_threads=set()
    for item in checkpointer.list(None):
        all_threads.add(item.config['configurable']['thread_id'])
    
    return list(all_threads)