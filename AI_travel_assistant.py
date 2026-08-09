import streamlit as st
from groq import Groq


# 1. Page Configuration

st.set_page_config(
    page_title="AI Travel Assistant",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# 2. Initialize Groq Client & Session State

# Pass your actual Groq API key directly into the client initialization
client = Groq(api_key="Enter your api key")

if "messages" not in st.session_state:
    st.session_state.messages = []


# 3. Sidebar Configuration

st.sidebar.title("✈️ Travel Settings")

# Destination Input
destination = st.sidebar.text_input(
    "Target Destination",
    placeholder="e.g., Tokyo, Japan",
    help="Enter a destination to tailor your travel recommendations."
)

st.sidebar.divider()

# Metrics Display
total_messages = len(st.session_state.messages)
st.sidebar.metric(label="Total Messages", value=total_messages)

# Clear Chat Button
if st.sidebar.button("🧹 Clear Chat History", use_container_width=True):
    st.session_state.messages = []
    st.rerun()

# Download Conversation Option
if st.session_state.messages:
    # Format chat history as plain text
    formatted_chat = ""
    for msg in st.session_state.messages:
        formatted_chat += f"[{msg['role'].upper()}]: {msg['content']}\n\n"
    
    st.sidebar.download_button(
        label="📥 Export Travel Plan",
        data=formatted_chat,
        file_name="travel_plan.txt",
        mime="text/plain",
        use_container_width=True
    )


# 4. Main Page UI & Title

st.title("🧳 AI Travel Assistant")
st.markdown(
    "Welcome! Ask questions about your upcoming trip, request itineraries, or get recommendations "
    "for accommodations, food, attractions, and local travel tips."
)

if destination:
    st.info(f"📍 **Current Destination:** {destination}")


# 5. Display Previous Chat Messages

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# 6. Process New User Query

if user_prompt := st.chat_input("Ask anything about your travel plans..."):
    # Display user input in UI
    st.chat_message("user").markdown(user_prompt)
    
    # Append user prompt to state
    st.session_state.messages.append({"role": "user", "content": user_prompt})

    # Build Dynamic System Prompt
    system_instruction = (
        "You are an expert AI Travel Assistant. Your goal is to provide helpful, structured, "
        "and personalized travel advice including attractions, food, hotels, itineraries, and tips."
    )
    if destination:
        system_instruction += f" Focus all recommendations specifically on **{destination}** unless instructed otherwise."

    # Prepare context array with system prompt and chat history
    api_messages = [{"role": "system", "content": system_instruction}]
    for msg in st.session_state.messages:
        api_messages.append({"role": msg["role"], "content": msg["content"]})

    # Generate response from Groq API
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        
        try:
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=api_messages,
                temperature=0.7,
                max_tokens=1024
            )
            
            ai_response = response.choices[0].message.content
            message_placeholder.markdown(ai_response)
            
            # Save assistant response to state
            st.session_state.messages.append({"role": "assistant", "content": ai_response})
            
            # Refresh to sync counters and UI
            st.rerun()

        except Exception as e:
            st.error(f"Error generating response: {str(e)}")