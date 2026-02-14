import google.generativeai as genai
from src.config import settings
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self):
        try:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel(settings.MODEL_NAME)
            logger.info(f"Gemini service initialized with model: {settings.MODEL_NAME}")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini service: {e}")
            raise

    def generate_response(self, prompt: str, context: List[Dict[str, str]] = None) -> str:
        """
        Generates a response from Gemini, taking into account optional context.
        Context should be a list of dicts with 'role' and 'content'.
        """
        try:
            chat_history = []
            if context:
                for msg in context:
                    # Map 'assistant' role to 'model' for Gemini if needed, 
                    # though 'user' and 'model' are standard.
                    role = "model" if msg["role"] == "assistant" else "user"
                    chat_history.append({"role": role, "parts": [msg["content"]]})

            chat = self.model.start_chat(history=chat_history)
            response = chat.send_message(prompt)
            return response.text
        except Exception as e:
            logger.error(f"Error generating response from Gemini: {e}")
            return "Lo siento, tuve un problema procesando tu solicitud."

    def extract_search_parameters(self, user_input: str) -> Dict[str, str]:
        """
        Extracts search query and location from user input using the LLM.
        Returns a generic dict/JSON.
        """
        prompt = f"""
        Extract the search query (business type) and location (city/area) from the following text:
        "{user_input}"
        
        Return ONLY a JSON object with keys "query" and "location". 
        If specific location is missing, infer it or set to empty string.
        Example: {{"query": "dentists", "location": "Madrid"}}
        """
        try:
            response = self.model.generate_content(prompt)
            # Simple cleanup to ensure valid JSON (strip markdown code blocks if any)
            text = response.text.replace("```json", "").replace("```", "").strip()
            import json
            return json.loads(text)
        except Exception as e:
            logger.error(f"Error extracting parameters: {e}")
            return {"query": user_input, "location": ""}

gemini_service = GeminiService()
