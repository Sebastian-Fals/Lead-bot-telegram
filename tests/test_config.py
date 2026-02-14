from src.config import Settings
import os

def test_settings_load_from_env():
    """Test that settings can be loaded from environment variables."""
    os.environ["TELEGRAM_TOKEN"] = "test_token"
    os.environ["GEMINI_API_KEY"] = "test_gemini_key"
    os.environ["SUPABASE_URL"] = "test_supabase_url"
    os.environ["SUPABASE_KEY"] = "test_supabase_key"
    os.environ["SERPAPI_KEY"] = "test_serpapi_key"
    os.environ["GOOGLE_SHEETS_CREDENTIALS_JSON"] = "test_creds.json"
    
    settings = Settings()
    
    assert settings.TELEGRAM_TOKEN == "test_token"
    assert settings.GEMINI_API_KEY == "test_gemini_key"
    assert settings.MODEL_NAME == "gemini-2.5-flash" # Default value
