import re
import requests
from bs4 import BeautifulSoup
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Email regex pattern
EMAIL_PATTERN = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')

def extract_email_from_url(url: str, timeout: int = 3) -> str:
    """
    Extracts an email address from a website URL.
    
    Args:
        url: The website URL to scrape
        timeout: Maximum seconds to wait for response
        
    Returns:
        First email found or "N/A" if none found
    """
    if not url:
        return "N/A"
    
    try:
        # Add http:// if missing
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        # Fetch website content
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, timeout=timeout, headers=headers, allow_redirects=True)
        response.raise_for_status()
        
        # Parse HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Search in common locations first (faster)
        # 1. mailto: links
        for link in soup.find_all('a', href=True):
            if link['href'].startswith('mailto:'):
                email = link['href'].replace('mailto:', '').split('?')[0]
                if EMAIL_PATTERN.match(email):
                    logger.info(f"Found email via mailto: {email}")
                    return email
        
        # 2. Search in visible text
        text_content = soup.get_text()
        emails = EMAIL_PATTERN.findall(text_content)
        
        if emails:
            # Filter out common false positives
            valid_emails = [
                e for e in emails 
                if not any(skip in e.lower() for skip in ['example.com', 'test.com', 'sentry'])
            ]
            if valid_emails:
                logger.info(f"Found email in text: {valid_emails[0]}")
                return valid_emails[0]
        
        logger.warning(f"No email found on {url}")
        return "N/A"
        
    except requests.Timeout:
        logger.warning(f"Timeout scraping {url}")
        return "N/A"
    except requests.RequestException as e:
        logger.debug(f"Request error for {url}: {e}")
        return "N/A"
    except Exception as e:
        logger.error(f"Unexpected error scraping {url}: {e}")
        return "N/A"
