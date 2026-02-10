import streamlit as st
import streamlit.components.v1 as components
from agent import GameGeneratorAgent
from publisher import GamePublisher
from dotenv import load_dotenv
import os

load_dotenv()

# Set page config
st.set_page_config(
    page_title="AI Puzzle Game Builder for Kids",
    page_icon="🧩",
    layout="wide"
)

# Sidebar for Configuration
with st.sidebar:
    st.header("About")
    st.markdown("This agent builds educational puzzle games for kids aged 4-13 using Groq.")
    st.markdown("---")
    st.markdown("Powered by **Streamlit** & **Groq**.")

# Main Interface
st.title("🧩 AI Puzzle Game Builder")
st.markdown("Create custom, age-appropriate puzzle games in seconds!")

# Input Form
col1, col2, col3 = st.columns(3)

with col1:
    topic = st.text_input("Game Topic", placeholder="e.g., Space, Dinosaurs, Math")

with col2:
    age_group = st.selectbox("Age Group", ["4-6 (Kids)", "7-9 (Elementary)", "10-12 (Pre-Teen)", "13-15 (Teen)"])

with col3:
    game_type = st.selectbox("Game Type", ["Memory Match", "Quiz/Trivia", "Platformer", "Puzzle/Logic"])
    
    difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])
    
    if game_type == "Quiz/Trivia":
        game_length = st.slider("Number of Questions", min_value=3, max_value=20, value=5)
    else:
        game_length = st.slider("Game Length/Levels", min_value=1, max_value=10, value=3)

generate_btn = st.button("Generate Game 🚀", type="primary")

# Output Area
if "generated_game_html" not in st.session_state:
    st.session_state.generated_game_html = None

if generate_btn:
    if not os.getenv("GROQ_API_KEY"):
        st.error("API Key not found. Please set GROQ_API_KEY in .env file.")
    elif not topic:
        st.warning("Please enter a topic for the game.")
    else:
        with st.spinner("Generating your game..."):
            try:
                agent = GameGeneratorAgent()
                game_html = agent.generate_game(topic, age_group, game_type, difficulty, game_length)
                st.session_state.generated_game_html = game_html
                st.success("Game Generated Successfully!")
                
                # Auto-Publish Option
                if os.getenv("NETLIFY_AUTH_TOKEN"):
                    if st.button("Publish to Web 🌍"):
                        with st.spinner("Publishing to Netlify..."):
                            publisher = GamePublisher()
                            result = publisher.publish_to_netlify(game_html)
                            
                            if result['success']:
                                st.balloons()
                                st.success(f"Published Successfully! [Click here to play]({result['url']})")
                                with st.expander("Admin Details"):
                                    st.json(result)
                            else:
                                st.error(f"Publishing Failed: {result['error']}")
                else:
                    st.warning("Set NETLIFY_AUTH_TOKEN in .env to enable one-click publishing.")
            except Exception as e:
                st.error(f"An error occurred: {e}")

# Display Game
if st.session_state.generated_game_html:
    st.subheader("Play Your Game!")
    # Render the game in an iframe
    components.html(st.session_state.generated_game_html, height=600, scrolling=True)
    
    with st.expander("View Generated Code"):
        st.code(st.session_state.generated_game_html, language="html")
