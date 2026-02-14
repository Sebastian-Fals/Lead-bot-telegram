import pytest
from unittest.mock import MagicMock, patch
from src.features.ai.gemini_service import GeminiService
from src.config import settings

@pytest.fixture
def mock_genai():
    with patch("src.features.ai.gemini_service.genai") as mock:
        yield mock

def test_extract_search_parameters(mock_genai):
    """Test parameter extraction logic."""
    # Setup mock
    mock_model = MagicMock()
    mock_genai.GenerativeModel.return_value = mock_model
    
    # Mock response
    mock_response = MagicMock()
    # Return a valid JSON string
    mock_response.text = '{"query": "pizzerias", "location": "Madrid"}'
    mock_model.generate_content.return_value = mock_response
    
    service = GeminiService()
    result = service.extract_search_parameters("Busco pizzerias en Madrid")
    
    assert result["query"] == "pizzerias"
    assert result["location"] == "Madrid"

def test_extract_search_parameters_failure(mock_genai):
    """Test failure in parameter extraction."""
    mock_model = MagicMock()
    mock_genai.GenerativeModel.return_value = mock_model
    
    mock_model.generate_content.side_effect = Exception("API Error")
    
    service = GeminiService()
    result = service.extract_search_parameters("Busco algo")
    
    # Should fallback to basic object
    assert result["query"] == "Busco algo"
    assert result["location"] == ""
