import google.generativeai as genai
import os
from prompts import get_system_prompt

class GameGeneratorAgent:
    def __init__(self, api_key=None, model_name="gemini-1.5-flash"):
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("API Key is required. Please set GOOGLE_API_KEY environment variable or pass it to the constructor.")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(
            model_name=model_name,
            system_instruction=get_system_prompt()
        )

    def generate_game(self, topic, age_group, game_type):
        """
        Generates a game based on the user's input.
        """
        prompt = f"""
        Create a {game_type} game for a {age_group} year old child about {topic}.
        
        Requirements:
        1. Theme: {topic}
        2. Difficulty: Appropriate for {age_group} years old.
        3. Mechanics: {game_type} specific mechanics.
        
        Generate the full HTML code now.
        """
        
        try:
            response = self.model.generate_content(prompt)
            # Basic cleanup if the model still returns markdown
            content = response.text.replace("```html", "").replace("```", "")
            return content
        except Exception as e:
            return f"<h1>Error Generating Game</h1><p>{str(e)}</p>"
