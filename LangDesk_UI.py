import streamlit as st
from LangDesk_backend import chatbot
from langchain_core.messages import HumanMessage,AIMessageChunk


#**********************************************session setup****************************************************

#st.session_state is a dictionary whose content doesn't change when this file is executed from start again untill we mannually refresh it

if 'message_history' not in st.session_state :
    st.session_state['message_history']=[]


#**********************************************thread setup****************************************************

config = {"configurable": {"thread_id": 'thread_id'}}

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

        
