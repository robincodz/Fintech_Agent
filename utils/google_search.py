"""
Google Custom Search API Wrapper

This module provides a wrapper around the Google Custom Search API for executing
web searches and retrieving structured results. It handles API authentication,
request formatting, error handling, and rate limiting.

Requirements: 3.1, 3.2, 3.4
"""

import os
import time
from typing import List, Dict, Optional
from datetime import datetime
from urllib.parse import urlparse
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class GoogleSearchClient:
    """
    Client for interacting with Google Custom Search API.
    
    This client handles authentication, request execution, and error handling
    for the Custom Search API. It supports pagination and rate limit handling.
    
    Requirements: 3.1, 3.4
    """
    
    def __init__(self):
        """
        Initialize the Google Search client with API credentials.
        
        Raises:
            ValueError: If required environment variables are not set
        """
        self.api_key = os.getenv('GOOGLE_SEARCH_API_KEY')
        self.search_engine_id = os.getenv('GOOGLE_SEARCH_ENGINE_ID')
        
        if not self.api_key:
            raise ValueError("GOOGLE_SEARCH_API_KEY environment variable not set")
        if not self.search_engine_id:
            raise ValueError("GOOGLE_SEARCH_ENGINE_ID environment variable not set")
        
        self.base_url = "https://www.googleapis.com/customsearch/v1"
        self.max_retries = 3
        self.retry_delay = 2  # seconds
    
    def search(
        self,
        query: str,
        num_results: int = 10,
        start_index: int = 1
    ) -> List[Dict]:
        """
        Execute a search query and return structured results.
        
        Args:
            query: Search query string
            num_results: Number of results to retrieve (max 10 per request)
            start_index: Starting index for pagination (1-based)
            
        Returns:
            List of search result dictionaries with title, URL, snippet, etc.
            
        Raises:
            Exception: If API request fails after retries
            
        Requirements: 3.1, 3.2, 3.4
        """
        if not query or not query.strip():
            return []
        
        # Limit to 10 results per request (API limitation)
        num_results = min(num_results, 10)
        
        params = {
            'key': self.api_key,
            'cx': self.search_engine_id,
            'q': query.strip(),
            'num': num_results,
            'start': start_index
        }
        
        for attempt in range(self.max_retries):
            try:
                response = requests.get(
                    self.base_url,
                    params=params,
                    timeout=10
                )
                
                # Handle rate limiting (429) with exponential backoff
                if response.status_code == 429:
                    if attempt < self.max_retries - 1:
                        wait_time = self.retry_delay * (2 ** attempt)
                        time.sleep(wait_time)
                        continue
                    else:
                        raise Exception(f"Rate limit exceeded for query: {query}")
                
                # Raise exception for other HTTP errors
                response.raise_for_status()
                
                # Parse and structure results
                data = response.json()
                return self._parse_results(data)
                
            except requests.exceptions.Timeout:
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                else:
                    raise Exception(f"Timeout after {self.max_retries} attempts for query: {query}")
                    
            except requests.exceptions.RequestException as e:
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                else:
                    raise Exception(f"Request failed for query '{query}': {str(e)}")
        
        return []
    
    def _parse_results(self, data: Dict) -> List[Dict]:
        """
        Parse API response into structured result objects.
        
        Args:
            data: Raw JSON response from Custom Search API
            
        Returns:
            List of structured search result dictionaries
            
        Requirements: 3.2
        """
        results = []
        
        items = data.get('items', [])
        
        for item in items:
            # Extract URL and parse domain
            url = item.get('link', '')
            source_domain = self._extract_domain(url)
            
            # Extract publish date from metadata if available
            publish_date = self._extract_publish_date(item)
            
            result = {
                'title': item.get('title', ''),
                'url': url,
                'snippet': item.get('snippet', ''),
                'source_domain': source_domain,
                'publish_date': publish_date
            }
            
            results.append(result)
        
        return results
    
    def _extract_domain(self, url: str) -> str:
        """
        Extract domain name from URL.
        
        Args:
            url: Full URL string
            
        Returns:
            Domain name (e.g., 'sec.gov')
        """
        if not url:
            return ''
        
        try:
            parsed = urlparse(url)
            domain = parsed.netloc
            
            # Remove 'www.' prefix if present
            if domain.startswith('www.'):
                domain = domain[4:]
            
            return domain
        except Exception:
            return ''
    
    def _extract_publish_date(self, item: Dict) -> str:
        """
        Extract publish date from search result metadata.
        
        Args:
            item: Search result item from API response
            
        Returns:
            ISO format date string or empty string if not available
        """
        # Try to get date from pagemap metadata
        pagemap = item.get('pagemap', {})
        
        # Check metatags for article publish date
        metatags = pagemap.get('metatags', [])
        if metatags:
            meta = metatags[0]
            
            # Common date fields in metadata
            date_fields = [
                'article:published_time',
                'datePublished',
                'publishdate',
                'date',
                'dc.date',
                'og:published_time'
            ]
            
            for field in date_fields:
                if field in meta:
                    date_str = meta[field]
                    # Try to parse and normalize to ISO format
                    try:
                        # Handle ISO format dates
                        if 'T' in date_str:
                            return date_str.split('T')[0]
                        return date_str
                    except Exception:
                        continue
        
        # Fallback: return empty string if no date found
        return ''


def execute_search(query: str, num_results: int = 10) -> List[Dict]:
    """
    Convenience function to execute a single search query.
    
    Args:
        query: Search query string
        num_results: Number of results to retrieve (max 10)
        
    Returns:
        List of search result dictionaries
        
    Requirements: 3.1, 3.2
    """
    client = GoogleSearchClient()
    return client.search(query, num_results)
