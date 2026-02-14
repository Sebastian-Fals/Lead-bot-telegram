from serpapi import GoogleSearch
from src.config import settings
from src.features.leads.email_extractor import extract_email_from_url
import logging
from typing import List, Dict, Any
from concurrent.futures import ThreadPoolExecutor

logger = logging.getLogger(__name__)

class SerpApiService:
    def __init__(self):
        self.api_key = settings.SERPAPI_KEY

    def search_businesses(self, query: str, location: str, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Searches for businesses using SerpApi (Google Maps engine).
        Returns a list of dictionaries with business details.
        
        Optimized with concurrency for email extraction and deduplication.
        """
        if not self.api_key:
            logger.error("SerpApi Key is missing.")
            return []

        search_query = f"{query} in {location}" if location else query
        
        params = {
            "engine": "google_maps",
            "q": search_query,
            "api_key": self.api_key,
            "type": "search",
            # 'll' parameter is optional/contextual. SerpApi often handles location better via 'q'.
        }

        unique_leads = []
        seen_place_ids = set()
        raw_items_to_process = []
        
        try:
            # 1. Fetch all raw results from SerpApi (Pagination)
            # We fetch more than limit if needed to account for duplicates, 
            # but for simplicity we stop when we have enough unique RAW candidates to process
            # or when SerpApi stops returning results.
            
            # Fetch in batches of 20
            for start in range(0, limit, 20):
                if len(unique_leads) >= limit: # Pre-check (though we count processing later)
                    break
                
                current_params = params.copy()
                current_params["start"] = start
                
                logger.info(f"SerpApi Search: {search_query}, start={start}")
                search = GoogleSearch(current_params)
                results = search.get_dict()
                
                if "error" in results:
                    logger.error(f"SerpApi Error: {results['error']}")
                    break

                local_results = results.get("local_results", [])
                if not local_results:
                    logger.warning("No local_results found in SerpApi response.")
                    break
                
                for item in local_results:
                    place_id = item.get("place_id")
                    
                    # Deduplication
                    if place_id and place_id in seen_place_ids:
                        continue
                    
                    if place_id:
                        seen_place_ids.add(place_id)
                    
                    raw_items_to_process.append(item)
                    
                    if len(raw_items_to_process) >= limit:
                        break
                
                if len(raw_items_to_process) >= limit:
                    break

            # 2. Process Email Extraction in Parallel
            # We use max_workers=10 to be polite but faster.
            logger.info(f"Processing {len(raw_items_to_process)} leads concurrently...")
            
            with ThreadPoolExecutor(max_workers=20) as executor:
                # Map returns results in order
                processed_leads = list(executor.map(self._process_lead_item, raw_items_to_process))
            
            # Filter out any Nones if processing failed (though _process_lead_item handles safe returns)
            unique_leads = [lead for lead in processed_leads if lead]
            
            return unique_leads[:limit]

        except Exception as e:
            logger.error(f"Error searching SerpApi: {e}")
            return []

    def _process_lead_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Helper method to process a single lead item:
        - Extract details
        - Scrape email (Blocking I/O)
        """
        try:
            # Extract available fields
            gps = item.get("gps_coordinates", {})
            lat = gps.get("latitude")
            lng = gps.get("longitude")
            
            # Construct Google Maps Link
            maps_link = f"https://www.google.com/maps/search/?api=1&query={lat},{lng}" if lat and lng else None
            if not maps_link and item.get("place_id"):
                    maps_link = f"https://www.google.com/maps/place/?q=place_id:{item.get('place_id')}"

            # Extract email from website if available
            website = item.get("website")
            # This is the slow part that benefits from concurrency
            email = extract_email_from_url(website) if website else "N/A"

            lead = {
                "name": item.get("title"),
                "address": item.get("address"),
                "phone": item.get("phone"),
                "website": website,
                "rating": item.get("rating"),
                "reviews": item.get("reviews"),
                "type": item.get("type"),
                "latitude": lat,
                "longitude": lng,
                "maps_link": maps_link,
                "place_id": item.get("place_id"),
                "email": email
            }
            return lead
        except Exception as e:
            logger.error(f"Error processing lead item: {e}")
            # Return basic info even if email extraction fails entirely (though extract_email handles its own errors)
            return {
                "name": item.get("title", "Unknown"),
                "email": "Error"
            }

serpapi_service = SerpApiService()
