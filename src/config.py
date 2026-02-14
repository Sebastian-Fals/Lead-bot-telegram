from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    # Telegram
    TELEGRAM_TOKEN: str = Field(..., description="Telegram Bot Token")

    # AI (Gemini)
    GEMINI_API_KEY: str = Field(..., description="Google Gemini API Key")
    MODEL_NAME: str = Field("gemini-1.5-flash", description="Gemini Model Name")

    # Supabase
    SUPABASE_URL: str = Field(..., description="Supabase Project URL")
    SUPABASE_KEY: str = Field(..., description="Supabase Anon Key")

    # SerpApi Configuration
    SERPAPI_KEY: str = Field(..., description="SerpApi API Key")

settings = Settings()
