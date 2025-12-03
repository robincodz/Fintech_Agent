"""
Content Fetcher Utility

This module provides utilities for fetching HTML content from URLs and extracting
article text using BeautifulSoup4 and Newspaper3k. It handles HTTP requests,
timeouts, and parsing errors gracefully.

Requirements: 5.1, 5.2, 5.4
"""

import requests
from typing import Optional, Dict
from bs4 import BeautifulSoup
from newspaper import Article
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class ContentFetcher:
    """
    Client for fetching and parsing web content.
    
    This client handles HTTP requests, HTML parsing, and article text extraction
    with proper error handling and timeout management.
    
    Requirements: 5.1, 5.2, 5.4
    """
    
    def __init__(self, timeout: int = 30, max_content_size: int = 10 * 1024 * 1024):
        """
        Initialize the content fetcher with configuration.
        
        Args:
            timeout: Request timeout in seconds (default: 30)
            max_content_size: Maximum content size in bytes (default: 10MB)
        """
        self.timeout = timeout
        self.max_content_size = max_content_size
        # More realistic browser headers to avoid bot detection
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0'
        }
    
    def fetch_content(self, url: str) -> Optional[Dict[str, str]]:
        """
        Fetch and extract article content from a URL.
        
        This method fetches the HTML content, extracts the article text using
        Newspaper3k, and returns structured content information.
        
        Args:
            url: URL to fetch content from
            
        Returns:
            Dictionary with 'html', 'text', 'title', and 'authors' keys,
            or None if fetching/parsing fails
            
        Requirements: 5.1, 5.2, 5.4
        """
        if not url or not url.strip():
            return None
        
        try:
            # Fetch HTML content (Requirement 5.1)
            response = requests.get(
                url,
                headers=self.headers,
                timeout=self.timeout,
                stream=True
            )
            
            # Check response status
            response.raise_for_status()
            
            # Check content size
            content_length = response.headers.get('content-length')
            if content_length and int(content_length) > self.max_content_size:
                return None
            
            # Get HTML content
            html_content = response.text
            
            # Extract article text using Newspaper3k (Requirement 5.2)
            article = Article(url)
            article.set_html(html_content)
            article.parse()
            
            # Return structured content
            return {
                'html': html_content,
                'text': article.text,
                'title': article.title,
                'authors': article.authors
            }
            
        except requests.exceptions.Timeout:
            # Handle timeout gracefully (Requirement 5.4)
            return None
            
        except requests.exceptions.RequestException:
            # Handle request errors gracefully (Requirement 5.4)
            return None
            
        except Exception:
            # Handle parsing errors gracefully (Requirement 5.4)
            return None
    
    def extract_text_with_beautifulsoup(self, html: str) -> Optional[str]:
        """
        Extract text from HTML using BeautifulSoup as fallback.
        
        This method provides a fallback extraction method when Newspaper3k fails.
        
        Args:
            html: HTML content string
            
        Returns:
            Extracted text or None if parsing fails
            
        Requirements: 5.2
        """
        if not html:
            return None
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Remove script and style elements
            for script in soup(['script', 'style', 'nav', 'header', 'footer']):
                script.decompose()
            
            # Get text
            text = soup.get_text(separator=' ', strip=True)
            
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            return text if text else None
            
        except Exception:
            return None


def fetch_article_content(url: str) -> Optional[Dict[str, str]]:
    """
    Convenience function to fetch article content from a URL.
    
    Args:
        url: URL to fetch content from
        
    Returns:
        Dictionary with content information or None if fetching fails
        
    Requirements: 5.1, 5.2
    """
    fetcher = ContentFetcher()
    return fetcher.fetch_content(url)
