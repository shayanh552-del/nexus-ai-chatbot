import streamlit as st
import requests

# 1. Initialize Page Configuration
st.set_page_config(
    page_title="Nexus AI Engine",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# FastAPI Server URL (Make sure your FastAPI server is running on this port)
FASTAPI_URL = "http://127.0.0.1:8000/chat"

# 2. Sleek UI Layout Header
st.title("🧠 Nexus AI Hub")
st.caption("University Core Intelligence Framework & Research Assistant")
st.markdown("---")

# 3. Sidebar Control Panel
with st.sidebar:
    st.title("🛠️ Workspace Settings")
    st.subheader("Model Configurations")
    
    model_type = st.selectbox(
        "LLM Architecture", 
        ["GPT-4o Mini", "Llama 3 (Local)", "Claude 3.5 Sonnet"]
    )
    
    temperature = st.slider(
        "Creativity (Temperature)", 
        min_value=0.0, 
        max_value=1.0, 
        value=0.7, 
        step=0.1
    )
    
    st.markdown("---")
    st.subheader("Session Controls")
    if st.button("自由 Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# 4. Initialize Core Session History
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "type": "text", "content": "Hello! I am Nexus, your research companion. Ask me anything, and I will generate structured insights."}
    ]

# 5. Render Message Exchanges Safely
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["type"] == "structured":
            # Display beautifully structured research response cards
            data = msg["content"]
            st.markdown(f"### 📌 Topic: {data.get('topic', 'N/A')}")
            st.markdown(data.get('summary', ''))
            
            if data.get('sources'):
                st.markdown(f"**📚 Sources:** {', '.join(data['sources'])}")
            if data.get('tools_used'):
                st.markdown(f"**⚙️ Tools Used:** {', '.join(data['tools_used'])}")
        else:
            st.markdown(msg["content"])

# 6. User Action Field
if user_input := st.chat_input("Type your message here..."):
    # Render user response instantly
    with st.chat_message("user"):
        st.markdown(user_input)
    st.session_state.messages.append({"role": "user", "type": "text", "content": user_input})
    
    # Call your real FastAPI Backend Agent
    with st.chat_message("assistant"):
        with st.spinner("Analyzing and conducting research..."):
            try:
                # Send HTTP POST request to FastAPI
                response = requests.post(FASTAPI_URL, json={"message": user_input})
                
                if response.status_code == 200:
                    api_data = response.json()
                    
                    if "error" in api_data:
                        st.error(f"Agent Formatting Error: {api_data['error']}")
                        bot_msg = {"role": "assistant", "type": "text", "content": f"Error: {api_data['error']}"}
                    else:
                        # Display the beautiful research output format
                        st.markdown(f"### 📌 Topic: {api_data.get('topic', 'N/A')}")
                        st.markdown(api_data.get('summary', ''))
                        
                        if api_data.get('sources'):
                            st.markdown(f"**📚 Sources:** {', '.join(api_data['sources'])}")
                        if api_data.get('tools_used'):
                            st.markdown(f"**⚙️ Tools Used:** {', '.join(api_data['tools_used'])}")
                        
                        bot_msg = {"role": "assistant", "type": "structured", "content": api_data}
                else:
                    st.error("Could not connect to the Backend FastAPI server.")
                    bot_msg = {"role": "assistant", "type": "text", "content": "Error: Failed to fetch response from server."}
                    
            except Exception as e:
                st.error(f"Connection Error: Is your FastAPI server running? ({str(e)})")
                bot_msg = {"role": "assistant", "type": "text", "content": "Error: Connection refused."}
                
    st.session_state.messages.append(bot_msg)