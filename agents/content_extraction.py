"""
Content Extraction Agent

This agent fetches full HTML content from prioritized search results, extracts
article text, and uses the Gemini API to extract structured intelligence including
regulatory information, compliance deadlines, and business impact details.

Requirements: 5.1, 5.2, 5.3, 5.4, 5.5
"""

import os
import json
from typing import List, Dict, Optional
from workflow import FintechAgentState
from utils.content_fetcher import ContentFetcher
from utils import log_error, retry_with_backoff, increment_retry_count
from config.prompts import CONTENT_EXTRACTION_PROMPT
from config.fintech_config import MAX_RETRIES, BACKOFF_FACTOR
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()


def content_extraction_agent(state: FintechAgentState) -> FintechAgentState:
    """
    Extract full content and structured intelligence from prioritized sources.
    
    This agent fetches HTML content from each prioritized result URL, extracts
    article text using BeautifulSoup4/Newspaper3k, and calls the Gemini API to
    extract structured intelligence. It handles extraction failures gracefully
    and continues with remaining URLs.
    
    Args:
        state: Current workflow state containing prioritized_results
        
    Returns:
        Updated state with extracted_intel populated
        
    Requirements:
        - 5.1: Fetch full HTML content from each prioritized result URL
        - 5.2: Extract article text using BeautifulSoup4/Newspaper3k
        - 5.3: Use Gemini API to extract structured intelligence
        - 5.4: Handle extraction failures gracefully and continue with remaining URLs
        - 5.5: Output enriched content objects with extracted intelligence
    """
    prioritized_results = state.get('prioritized_results', [])
    errors = state.get('errors', [])
    
    if not prioritized_results:
        # No results to extract content from
        state['extracted_intel'] = []
        return state
    
    # Initialize Gemini API
    api_key = os.getenv('GOOGLE_API_KEY')
    if not api_key:
        error_entry = log_error(
            ValueError('GOOGLE_API_KEY environment variable not set'),
            context={},
            agent_name='content_extraction'
        )
        errors.append(error_entry)
        state['errors'] = errors
        state['extracted_intel'] = []
        return state
    
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.5-flash')
    
    # Initialize content fetcher
    fetcher = ContentFetcher()
    
    # Extract intelligence from each result
    extracted_intel: List[Dict] = []
    
    for result in prioritized_results:
        url = result.get('url', '')
        title = result.get('title', '')
        source_domain = result.get('source_domain', '')
        credibility_score = result.get('credibility_score', 1)
        
        if not url:
            continue
        
        try:
            # Fetch full HTML content and extract article text (Requirements 5.1, 5.2)
            content = fetcher.fetch_content(url)
            
            if not content or not content.get('text'):
                # Content fetching failed, log and continue (Requirement 5.4)
                error_entry = log_error(
                    ValueError('Content extraction failed - no text extracted'),
                    context={'url': url},
                    agent_name='content_extraction'
                )
                errors.append(error_entry)
                continue
            
            article_text = content['text']
            
            # Truncate article text if too long (to stay within API limits)
            max_text_length = 50000  # characters
            if len(article_text) > max_text_length:
                article_text = article_text[:max_text_length] + "..."
            
            # Call Gemini API to extract structured intelligence (Requirement 5.3)
            intelligence = _extract_intelligence_with_gemini(
                model=model,
                title=title,
                url=url,
                article_text=article_text,
                state=state
            )
            
            if intelligence:
                # Add metadata to intelligence object
                intelligence['url'] = url
                intelligence['title'] = title
                intelligence['source_domain'] = source_domain
                intelligence['credibility_score'] = credibility_score
                
                extracted_intel.append(intelligence)
            else:
                # Intelligence extraction failed, log and continue (Requirement 5.4)
                error_entry = log_error(
                    ValueError('Intelligence extraction failed'),
                    context={'url': url},
                    agent_name='content_extraction'
                )
                errors.append(error_entry)
                continue
            
        except Exception as e:
            # Handle extraction failures gracefully and continue (Requirement 5.4)
            error_entry = log_error(
                e,
                context={'url': url, 'error': 'Content extraction error'},
                agent_name='content_extraction'
            )
            errors.append(error_entry)
            continue
    
    # Update state with extracted intelligence (Requirement 5.5)
    state['extracted_intel'] = extracted_intel
    state['errors'] = errors
    
    return state


def _extract_intelligence_with_gemini(
    model,
    title: str,
    url: str,
    article_text: str,
    state: Dict
) -> Optional[Dict]:
    """
    Extract structured intelligence from article text using Gemini API.
    
    Args:
        model: Gemini model instance
        title: Article title
        url: Article URL
        article_text: Extracted article text
        state: Current workflow state for retry tracking
        
    Returns:
        Dictionary with structured intelligence fields or None if extraction fails
        
    Requirements: 5.3, 5.5
    """
    # Format prompt with article information
    prompt = CONTENT_EXTRACTION_PROMPT.format(
        title=title,
        url=url,
        article_text=article_text
    )
    
    # Define the API call function for retry logic
    def call_gemini_api():
        response = model.generate_content(prompt)
        
        # Extract text from response
        response_text = response.text.strip()
        
        # Parse JSON response
        # Remove markdown code blocks if present
        if response_text.startswith('```json'):
            response_text = response_text[7:]
        if response_text.startswith('```'):
            response_text = response_text[3:]
        if response_text.endswith('```'):
            response_text = response_text[:-3]
        
        response_text = response_text.strip()
        
        # Parse JSON
        intelligence = json.loads(response_text)
        
        # Validate required fields exist
        required_fields = [
            'regulatory_body', 'jurisdiction', 'effective_date',
            'compliance_deadline', 'entities_affected', 'key_requirements',
            'penalties', 'operational_changes', 'cost_implications',
            'related_regulations'
        ]
        
        # Ensure all fields exist (use None/empty for missing)
        for field in required_fields:
            if field not in intelligence:
                if field in ['entities_affected', 'key_requirements', 'operational_changes', 'related_regulations']:
                    intelligence[field] = []
                else:
                    intelligence[field] = None
        
        return intelligence
    
    # Callback to increment retry count
    def on_retry_callback(attempt: int, error: Exception):
        increment_retry_count(state)
    
    try:
        # Use retry_with_backoff for API calls
        retry_func = retry_with_backoff(
            call_gemini_api,
            max_retries=MAX_RETRIES,
            backoff_factor=BACKOFF_FACTOR,
            exceptions=(json.JSONDecodeError, Exception),
            on_retry=on_retry_callback
        )
        
        return retry_func()
        
    except Exception:
        return None
