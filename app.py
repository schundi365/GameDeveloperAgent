import streamlit as st
import streamlit.components.v1 as components
from agent import GameGeneratorAgent
import os

# Set page config
st.set_page_config(
    page_title="AI Puzzle Game Builder for Kids",
    page_icon="🧩",
    layout="wide"
)

# Sidebar for Configuration
with st.sidebar:
    st.header("Configuration")
    api_key = st.text_input("Google API Key", type="password", help="Enter your Gemini API Key")
    if api_key:
        os.environ["GOOGLE_API_KEY"] = api_key
        # Check available models
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
            # Default to a flash model if available, else first one
            default_index = 0
            for i, m in enumerate(models):
                if "flash" in m:
                    default_index = i
                    break
            selected_model = st.selectbox("Select Model", models, index=default_index)
        except Exception as e:
            st.error(f"Error loading models: {e}")
            selected_model = "gemini-1.5-flash" # Fallback
    
    st.markdown("---")
    st.markdown("**About**")
    st.markdown("This agent builds educational puzzle games for kids aged 4-13 using Google Gemini.")

# Main Interface
st.title("🧩 AI Puzzle Game Builder")
st.markdown("Create custom, age-appropriate puzzle games in seconds!")

# Input Form
col1, col2, col3 = st.columns(3)

with col1:
    topic = st.text_input("Game Topic", placeholder="e.g., Space, Dinosaurs, Math")

with col2:
    age_group = st.selectbox("Age Group", ["4-6", "7-9", "10-13"])

with col3:
    game_type = st.selectbox("Game Type", ["Memory Match", "Quiz/Trivia", "Platformer", "Puzzle/Logic"])

generate_btn = st.button("Generate Game 🚀", type="primary")

# Output Area
if "generated_game_html" not in st.session_state:
    st.session_state.generated_game_html = None

if generate_btn:
    if not os.getenv("GOOGLE_API_KEY") and not api_key:
        st.error("Please enter a Google API Key in the sidebar.")
    elif not topic:
        st.warning("Please enter a topic for the game.")
    else:
        with st.spinner("Generating your game..."):
            try:
                agent = GameGeneratorAgent(api_key=api_key if api_key else None, model_name=selected_model)
                game_html = agent.generate_game(topic, age_group, game_type)
                st.session_state.generated_game_html = game_html
                st.success("Game Generated Successfully!")
            except Exception as e:
                st.error(f"An error occurred: {e}")

# Display Game
if st.session_state.generated_game_html:
    st.subheader("Play Your Game!")
    # Render the game in an iframe
    components.html(st.session_state.generated_game_html, height=600, scrolling=True)
    
    with st.expander("View Generated Code"):
        st.code(st.session_state.generated_game_html, language="html")
