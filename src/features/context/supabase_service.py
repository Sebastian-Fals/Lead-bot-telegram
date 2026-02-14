from supabase import create_client, Client
from src.config import settings
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class SupabaseService:
    def __init__(self):
        try:
            self.supabase: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
            logger.info("Supabase client initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Supabase client: {e}")
            raise

    def save_message(self, user_id: int, role: str, content: str) -> None:
        """Saves a message to the conversation history."""
        try:
            data = {
                "user_id": user_id,
                "role": role,
                "content": content
            }
            # Assuming a 'messages' table exists. 
            # If not, the user needs to create it. I will log a warning if it fails.
            self.supabase.table("messages").insert(data).execute()
        except Exception as e:
            logger.error(f"Error saving message to Supabase: {e}")

    def get_context(self, user_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """Retrieves the last N messages for context."""
        try:
            response = self.supabase.table("messages") \
                .select("role, content") \
                .eq("user_id", user_id) \
                .order("created_at", desc=True) \
                .limit(limit) \
                .execute()
            
            # Return reversed list to maintain chronological order for LLM
            return response.data[::-1] if response.data else []
        except Exception as e:
            logger.error(f"Error retrieving context from Supabase: {e}")
            return []

supabase_service = SupabaseService()
