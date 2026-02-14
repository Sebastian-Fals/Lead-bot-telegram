import sys
from unittest.mock import MagicMock
import os

# Set dummy env vars if not present (redundant if .env works, but safe)
os.environ.setdefault("TELEGRAM_TOKEN", "test")
os.environ.setdefault("GEMINI_API_KEY", "test")
os.environ.setdefault("SUPABASE_URL", "https://test.com")
os.environ.setdefault("SUPABASE_KEY", "test")
os.environ.setdefault("SERPAPI_KEY", "test")
os.environ.setdefault("GOOGLE_SHEETS_CREDENTIALS_JSON", "dummy.json")

# Mock external clients to prevent connection attempts during import
mock_gspread = MagicMock()
sys.modules["gspread"] = mock_gspread

mock_supabase = MagicMock()
sys.modules["supabase"] = mock_supabase

mock_genai = MagicMock()
sys.modules["google.generativeai"] = mock_genai
