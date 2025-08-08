from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from typing import TypedDict, Literal, Annotated
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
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

checkpoint=MemorySaver()

graph= StateGraph(ChatState)

graph.add_node('chat_node',chatNode)

graph.add_edge(START,'chat_node')
graph.add_edge('chat_node',END)

chatbot=graph.compile(checkpointer=checkpoint)

    