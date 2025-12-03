"""
Content Extraction Agent

This agent fetches full HTML content from prioritized search results, extracts
article text, and uses the Gemini API to extract structured intelligence including
regulatory information, compliance deadlines, and business impact details.

Requirements: 5.1, 5.2, 5.3, 5.4, 5.5
"""

import os
import json
import time
from typing import List, Dict, Optional
from workflow import FintechAgentState
from utils.content_fetcher import ContentFetcher
from config.prompts import CONTENT_EXTRACTION_PROMPT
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
        error_msg = "Content Extraction Error: GOOGLE_API_KEY environment variable not set"
        errors.append(error_msg)
        state['errors'] = errors
        state['extracted_intel'] = []
        return state
    
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.0-flash-exp')
    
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
                error_msg = f"Content extraction failed for URL: {url}"
                errors.append(error_msg)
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
                article_text=article_text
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
                error_msg = f"Intelligence extraction failed for URL: {url}"
                errors.append(error_msg)
                continue
            
            # Small delay to avoid rate limiting
            time.sleep(0.5)
            
        except Exception as e:
            # Handle extraction failures gracefully and continue (Requirement 5.4)
            error_msg = f"Content extraction error for URL '{url}': {str(e)}"
            errors.append(error_msg)
            continue
    
    # Update state with extracted intelligence (Requirement 5.5)
    state['extracted_intel'] = extracted_intel
    state['errors'] = errors
    
    return state


def _extract_intelligence_with_gemini(
    model,
    title: str,
    url: str,
    article_text: str
) -> Optional[Dict]:
    """
    Extract structured intelligence from article text using Gemini API.
    
    Args:
        model: Gemini model instance
        title: Article title
        url: Article URL
        article_text: Extracted article text
        
    Returns:
        Dictionary with structured intelligence fields or None if extraction fails
        
    Requirements: 5.3, 5.5
    """
    try:
        # Format prompt with article information
        prompt = CONTENT_EXTRACTION_PROMPT.format(
            title=title,
            url=url,
            article_text=article_text
        )
        
        # Call Gemini API with retry logic
        max_retries = 3
        for attempt in range(max_retries):
            try:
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
                
            except json.JSONDecodeError:
                # JSON parsing failed, retry
                if attempt < max_retries - 1:
                    time.sleep(1)
                    continue
                else:
                    return None
                    
            except Exception as e:
                # API call failed, retry
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
                else:
                    return None
        
        return None
        
    except Exception:
        return None
