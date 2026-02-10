import os
from groq import Groq
from dotenv import load_dotenv
from prompts import get_system_prompt

load_dotenv()

class GameGeneratorAgent:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        self.model_name = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        
        if not self.api_key:
            raise ValueError("API Key is required. Please set GROQ_API_KEY in .env file.")
        
        self.client = Groq(api_key=self.api_key)

    def generate_game(self, topic, age_group, game_type, difficulty, game_length):
        """
        Generates a game based on the user's input.
        """
        prompt = f"""
        Create a {game_type} game for a {age_group} year old child about {topic}.
        
        Requirements:
        1. Theme: {topic}
        2. Difficulty: {difficulty} (Appropriate for {age_group} years old).
        3. Mechanics: {game_type} specific mechanics.
        4. Length/Count: {game_length} items (questions, levels, or rounds).
        
        Generate the full HTML code now.
        """
        
        try:
            completion = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": get_system_prompt()
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model=self.model_name,
            )
            
            content = completion.choices[0].message.content
            # Basic cleanup if the model still returns markdown
            content = content.replace("```html", "").replace("```", "")
            return content
        except Exception as e:
            return f"<h1>Error Generating Game</h1><p>{str(e)}</p>"
