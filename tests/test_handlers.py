import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from src.features.chat.handlers import start_command, handle_message

@pytest.fixture
def mock_update():
    update = MagicMock()
    update.effective_user.id = 123456
    update.message.reply_text = AsyncMock()
    return update

@pytest.fixture
def mock_context():
    return MagicMock()

@pytest.mark.asyncio
async def test_start_command(mock_update, mock_context):
    """Test /start command."""
    with patch("src.features.chat.handlers.supabase_service") as mock_supa:
        mock_supa.save_message = MagicMock() # Blocking call wrapped in run_blocking? 
        # Wait, run_blocking executes passing func. The mock needs to be a regular func.
        
        await start_command(mock_update, mock_context)
        
        mock_update.message.reply_text.assert_called_once()
        assert "¡Hola!" in mock_update.message.reply_text.call_args[0][0]

@pytest.mark.asyncio
async def test_handle_message_search_intent(mock_update, mock_context):
    """Test message handling with search intent."""
    mock_update.message.text = "Dentists in Madrid"
    
    with patch("src.features.chat.handlers.supabase_service") as mock_supa, \
         patch("src.features.chat.handlers.gemini_service") as mock_gemini, \
         patch("src.features.chat.handlers.serpapi_service") as mock_serp, \
         patch("src.features.chat.handlers.sheets_service") as mock_sheets:
        
        # Mock extract parameters
        mock_gemini.extract_search_parameters.return_value = {"query": "Dentists", "location": "Madrid"}
        
        # Mock search results
        mock_serp.search_businesses.return_value = [{"name": "Dentist 1"}]
        
        # Mock sheet creation
        mock_sheets.create_lead_sheet.return_value = "http://sheet.url"
        
        await handle_message(mock_update, mock_context)
        
        # Should reply with "Buscando..." and then "Resultados..."
        assert mock_update.message.reply_text.call_count >= 2
        args_list = mock_update.message.reply_text.call_args_list
        last_call_text = args_list[-1][0][0]
        assert "http://sheet.url" in last_call_text

@pytest.mark.asyncio
async def test_handle_message_chat_intent(mock_update, mock_context):
    """Test message handling with chitchat intent (no location)."""
    mock_update.message.text = "Hola"
    
    with patch("src.features.chat.handlers.supabase_service") as mock_supa, \
         patch("src.features.chat.handlers.gemini_service") as mock_gemini:
        
        # Mock extract parameters (no specific location)
        mock_gemini.extract_search_parameters.return_value = {"query": "Hola", "location": ""}
        
        # Mock chat response
        mock_supa.get_context.return_value = []
        mock_gemini.generate_response.return_value = "Hola user!"
        
        await handle_message(mock_update, mock_context)
        
        mock_update.message.reply_text.assert_called_with("Hola user!")
