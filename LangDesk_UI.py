import streamlit as st
from LangDesk_backend import chatbot
from langchain_core.messages import HumanMessage,AIMessageChunk
import uuid
from LangDesk_backend import retreive_all_threads

#**********************************************utility functions****************************************************

def generate_thread_id():
    thread_id=uuid.uuid4()
    return thread_id

def reset_chat():
    thread_id=generate_thread_id()
    st.session_state['thread_id']=thread_id  # create and put new thread id for a new session
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history']=[] #empty the current chat of current session on the arrival on new session 


def add_thread(thread_id):                                 
    if 'thread_id' not in st.session_state['chat_threads'] :
         st.session_state['chat_threads'].append(thread_id)

def load_conversation(thread_id):
    state=chatbot.get_state(config={'configurable':{'thread_id':thread_id}})
    return state.values.get('messages',[]) #if there are no messages the return an empty list ,otherwise it might give error

#**********************************************session setup****************************************************

#st.session_state is a dictionary whose content doesn't change when this file is executed from start again untill we mannually refresh it

if 'message_history' not in st.session_state :
    st.session_state['message_history']=[]

if 'thread_id' not in st.session_state :
    st.session_state['thread_id']=generate_thread_id()

if 'chat_threads' not in st.session_state :
    st.session_state['chat_threads'] = retreive_all_threads()
    add_thread(st.session_state['thread_id'])


#**********************************************sidebar setup in ui****************************************************

st.sidebar.title('LangDesk')

if st.sidebar.button('New Chat') :       # when we click on button the if condtion will be true and it will call the reset_chat function
    reset_chat()

st.sidebar.header('My Conversations')

for thread_id in st.session_state['chat_threads'][::-1]:
  if st.sidebar.button(str(thread_id)):   #button expects string so converted ,if  button is clicked then load all the conversations and show the corresponding conversation to that thread_id
     st.session_state['thread_id']=thread_id
     messages=load_conversation(thread_id); 

     temp_messages = [ ]

     for msg in messages:
        if isinstance(msg, HumanMessage):
            role='user'
        else:
            role='assistant'
        temp_messages. append({'role' : role, 'content': msg.content})
     st.session_state['message_history']=temp_messages
#**********************************************thread setup****************************************************

config = {"configurable": {"thread_id": st.session_state['thread_id']}}

#**********************************************input and output setup****************************************************

# print the conversation history first then print new messages
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input=st.chat_input('Type here')

if user_input : 
    # first add the message into message history as Dictionary
    st.session_state['message_history'].append({'role':'user','content':user_input})
    with st.chat_message('user'):
        st.text(user_input)

    
    with st.chat_message('assistant'):
        ai_message = st.write_stream(
           message_chunk.content for message_chunk,metadata in  chatbot.stream(
            {"messages": [HumanMessage(content=user_input)]},
            config=config,
            stream_mode='messages'
        )
        if (
            isinstance(message_chunk, AIMessageChunk)
            and metadata.get("langgraph_node") == "chat_node"
            and message_chunk.content
            )
        )
        st.session_state['message_history'].append({'role':'assistant','content':ai_message})

        
