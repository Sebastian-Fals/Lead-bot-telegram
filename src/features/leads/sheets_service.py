import csv
import os
import logging
from datetime import datetime
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class CSVReportService:
    def __init__(self):
        # Ensure leads directory exists
        self.leads_dir = "leads_data"
        os.makedirs(self.leads_dir, exist_ok=True)

    def generate_report(self, title: str, leads: List[Dict[str, Any]]) -> str:
        """
        Generates a CSV report for the given leads.
        Returns the file path of the generated CSV.
        """
        safe_title = "".join([c for c in title if c.isalnum() or c in (' ', '-', '_')]).strip()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"leads_{safe_title}_{timestamp}.csv"
        filepath = os.path.join(self.leads_dir, filename)

        try:
            # Enhanced Headers
            headers = [
                "Name", 
                "Address", 
                "Phone", 
                "Website", 
                "Rating", 
                "Reviews", 
                "Google Maps Link", 
                "Email", 
                "Type",
                "Place ID"
            ]
            
            with open(filepath, mode='w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file)
                writer.writerow(headers)
                
                for lead in leads:
                    writer.writerow([
                        lead.get("name", ""),
                        lead.get("address", ""),
                        lead.get("phone", ""),
                        lead.get("website", ""),
                        lead.get("rating", ""),
                        lead.get("reviews", ""),
                        lead.get("maps_link", ""),
                        lead.get("email", ""),
                        lead.get("type", ""),
                        lead.get("place_id", "")
                    ])
            
            logger.info(f"Leads report generated: {filepath}")
            return filepath
        
        except Exception as e:
            logger.error(f"Failed to generate CSV report: {e}")
            return "Error generating report"

# Singleton instance
report_service = CSVReportService()
