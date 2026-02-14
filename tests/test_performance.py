import pytest
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from unittest.mock import MagicMock, patch
from src.features.leads.serpapi_service import serpapi_service
import time

def test_search_businesses_concurrency_and_deduplication():
    """
    Test para verificar:
    1. Deduplicación de place_id
    2. Ejecución concurrente (tiempo total < tiempo secuencial)
    """
    # Mock SerpApi response with duplicates
    mock_results_page_1 = {
        "local_results": [
            {"place_id": "1", "title": "Biz 1", "website": "http://biz1.com"},
            {"place_id": "2", "title": "Biz 2", "website": "http://biz2.com"},
        ]
    }
    mock_results_page_2 = {
        "local_results": [
            {"place_id": "2", "title": "Biz 2 Duplicate", "website": "http://biz2.com"}, # Duplicate
            {"place_id": "3", "title": "Biz 3", "website": "http://biz3.com"},
        ]
    }

    # Mock GoogleSearch
    with patch("src.features.leads.serpapi_service.GoogleSearch") as MockSearch:
        mock_instance = MockSearch.return_value
        # Return page 1 then page 2 then empty/repeats
        mock_instance.get_dict.side_effect = [mock_results_page_1, mock_results_page_2, {}]

        # Mock email extraction with delay to simulate network
        with patch("src.features.leads.serpapi_service.extract_email_from_url") as mock_extract:
            def slow_extract(url, timeout=3):
                time.sleep(1) # Simulate 1s latency per site
                return f"info@{url.replace('http://', '')}"
            
            mock_extract.side_effect = slow_extract

            start_time = time.time()
            # Request 10 leads (should get 3 unique)
            leads = serpapi_service.search_businesses("query", "loc", limit=10)
            end_time = time.time()
            duration = end_time - start_time

            # Assertions
            assert len(leads) == 3, f"Expected 3 unique leads, got {len(leads)}"
            ids = sorted([l["place_id"] for l in leads])
            assert ids == ["1", "2", "3"]
            
            # Performance check: 
            # 3 leads * 1s each = 3s sequential.
            # Parallel (20 workers) should be ~1s + overhead.
            # We assert it took less than 2s to prove concurrency.
            print(f"Time taken: {duration:.2f}s")
            assert duration < 2.5, "Concurrency does not seem to be working efficiently"

if __name__ == "__main__":
    test_search_businesses_concurrency_and_deduplication()
    print("Test passed!")
