import streamlit as st
import google.generativeai as genai
import requests

# --- API KEYS ---
GEMINI_KEY = "AIzaSyC4Fw-DKGABWHcXnKGA7e7ZQeNqpHeyHDs"
CRICKET_KEY = "55788f69-8a91-45af-8f77-e54bf3c8beae"

# --- CONFIGURATION ---
genai.configure(api_key=GEMINI_KEY)

st.set_page_config(page_title="IPL AI Expert", page_icon="🏏")

# --- CUSTOM CSS FOR STYLING ---
st.markdown("""
    <style>
    .stApp { background-color: #0e1117; color: white; }
    .chat-bubble { padding: 10px; border-radius: 15px; margin: 5px 0; }
    </style>
    """, unsafe_allow_html=True) # Changed from headers to html
# --- CRICKET DATA TOOLS ---
def get_ipl_live_data():
    """Fetches live scores and match details."""
    url = f"https://cricket.sportmonks.com/api/v2.0/livescores?api_token={CRICKET_KEY}&include=localteam,visitorteam,runs"
    try:
        response = requests.get(url)
        data = response.json()
        if not data.get('data'):
            return "No live IPL matches currently in progress."
        return str(data['data'])
    except:
        return "Error connecting to Cricket API."

def get_points_table():
    """Fetches league standings."""
    url = f"https://cricket.sportmonks.com/api/v2.0/standings?api_token={CRICKET_KEY}"
    try:
        response = requests.get(url)
        return str(response.json().get('data'))
    except:
        return "Could not fetch points table."

# --- AI INITIALIZATION ---
model = genai.GenerativeModel(
    # CHANGE THIS LINE:
    model_name='gemini-2.5-flash', # Use 2.5 Flash for better stability
    tools=[get_ipl_live_data, get_points_table],
    system_instruction="You are a friendly IPL expert. Use the provided tools for scores and stats."
)


# --- UI LAYOUT ---
st.title("🏏 IPL AI Scoreboard")
st.markdown("Ask me about live scores, team standings, or match updates!")

# Initialize chat history
if "messages" not in st. session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User Input
if prompt := st.chat_input("What is the score of the current match?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate AI response
    with st.chat_message("assistant"):
        chat = model.start_chat(enable_automatic_function_calling=True)
        response = chat.send_message(prompt)
        st.markdown(response.text)
        st.session_state.messages.append({"role": "assistant", "content": response.text})