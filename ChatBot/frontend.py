import streamlit as st
from backend import chatbot, getAllThreads
from langchain_core.messages import HumanMessage
import uuid

def generateThreadId():
    return uuid.uuid4()

def resetChat():
    thread_id=generateThreadId()
    st.session_state['thread_id']=thread_id
    addThread(st.session_state['thread_id'])
    st.session_state['message_history']=[]
    
def addThread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def loadConversation(thread_id):
    state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
    return state.values.get('messages', [])

if 'message_history' not in st.session_state:
    st.session_state['message_history']=[]

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generateThreadId()
    
if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads']=getAllThreads()

addThread(st.session_state['thread_id'])

CONFIG={'configurable':{'thread_id':st.session_state['thread_id']}}
    
st.sidebar.title('Langgraph chatbot')
if st.sidebar.button('New Chat'):
    resetChat()

st.sidebar.header('My Conversation')
for thread in st.session_state['chat_threads']:
    if st.sidebar.button(str(thread)):
        st.session_state['thread_id']=thread
        messages=loadConversation(thread)
        temp_messages=[]
        for message in messages:
            if isinstance(message,HumanMessage):
                role='user'
            else:
                role='assistant'
            temp_messages.append({'role':role,'content':message.content})
        st.session_state['message_history']=temp_messages
    
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])
        
user_input=st.chat_input('Enter your message')

if user_input:
    st.session_state['message_history'].append({'role':'user','content':user_input})
    
    with st.chat_message('user'):
        st.text(user_input)
    
    with st.chat_message('assistant'):
        ai_message=st.write_stream(
            chunk.content for chunk, metadata in chatbot.stream({'messages':[HumanMessage(content=user_input)]},config=CONFIG,stream_mode="messages")
            )
        
        st.session_state['message_history'].append({'role':'assistant','content':ai_message})
    
    
