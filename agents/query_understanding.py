"""
Query Understanding Agent

This agent parses natural language queries into structured format using the Gemini API.
It extracts intent, topic, category, time range, quantity, jurisdictions, and keywords
from user queries about financial regulations and compliance.

Requirements: 1.1, 1.2, 1.3, 1.4, 1.5
"""

import json
import os
from typing import Dict, Any
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from config.prompts import QUERY_UNDERSTANDING_PROMPT
from config.fintech_config import FINTECH_CATEGORIES, JURISDICTIONS, MAX_RETRIES, BACKOFF_FACTOR
from workflow import FintechAgentState
from utils import log_error, retry_with_backoff, increment_retry_count

# Load environment variables
load_dotenv()


def query_understanding_agent(state: FintechAgentState) -> FintechAgentState:
    """
    Parse user query into structured format.
    
    This agent takes a natural language query and uses the Gemini API to extract
    structured information including intent, topic, category, time range, quantity,
    jurisdictions, and keywords.
    
    Args:
        state: Current workflow state containing the user query
        
    Returns:
        Updated state with structured_query, category, and jurisdictions populated
        
    Requirements:
        - 1.1: Parse query and extract intent, topic, time range, quantity, keywords
        - 1.2: Classify topic into one of six categories
        - 1.3: Identify all jurisdictions referenced
        - 1.4: Produce structured query object
        - 1.5: Handle Gemini API errors with retry logic
    """
    query = state.get('query', '')
    
    if not query:
        error_entry = log_error(
            ValueError('Empty query provided'),
            context={},
            agent_name='query_understanding'
        )
        state['errors'].append(error_entry)
        return state
    
    # Initialize Gemini API client
    api_key = os.getenv('GOOGLE_API_KEY')
    if not api_key:
        error_entry = log_error(
            ValueError('GOOGLE_API_KEY not found in environment'),
            context={},
            agent_name='query_understanding'
        )
        state['errors'].append(error_entry)
        return state
    
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=api_key,
        temperature=0.1  # Low temperature for consistent parsing
    )
    
    # Format the prompt
    prompt = QUERY_UNDERSTANDING_PROMPT.format(query=query)
    
    # Define the API call function for retry logic
    def call_gemini_api():
        response = llm.invoke(prompt)
        response_text = response.content
        
        # Parse JSON response
        # Remove markdown code blocks if present
        if '```json' in response_text:
            response_text = response_text.split('```json')[1].split('```')[0].strip()
        elif '```' in response_text:
            response_text = response_text.split('```')[1].split('```')[0].strip()
        
        structured_query = json.loads(response_text)
        
        # Validate the structured query
        if not _validate_structured_query(structured_query):
            raise ValueError("Invalid structured query format")
        
        return structured_query
    
    # Callback to increment retry count
    def on_retry_callback(attempt: int, error: Exception):
        increment_retry_count(state)
    
    # Retry logic for API calls
    try:
        # Use retry_with_backoff for API calls
        retry_func = retry_with_backoff(
            call_gemini_api,
            max_retries=MAX_RETRIES,
            backoff_factor=BACKOFF_FACTOR,
            exceptions=(json.JSONDecodeError, ValueError, Exception),
            on_retry=on_retry_callback
        )
        
        structured_query = retry_func()
        
        # Update state with parsed information
        state['structured_query'] = structured_query
        state['category'] = structured_query.get('category', 'regulatory')
        state['jurisdictions'] = structured_query.get('jurisdictions', [])
        
    except json.JSONDecodeError as e:
        # Final attempt failed - log error and use default
        error_entry = log_error(
            e,
            context={'error': 'Failed to parse JSON response from Gemini API'},
            agent_name='query_understanding'
        )
        state['errors'].append(error_entry)
        
        # Set default structured query
        state['structured_query'] = _create_default_structured_query(query)
        state['category'] = 'regulatory'
        state['jurisdictions'] = []
        
    except Exception as e:
        # Final attempt failed - log error and use default
        error_entry = log_error(
            e,
            context={'error': 'Gemini API error'},
            agent_name='query_understanding'
        )
        state['errors'].append(error_entry)
        
        # Set default structured query
        state['structured_query'] = _create_default_structured_query(query)
        state['category'] = 'regulatory'
        state['jurisdictions'] = []
    
    return state


def _validate_structured_query(structured_query: Dict[str, Any]) -> bool:
    """
    Validate that the structured query contains all required fields.
    
    Args:
        structured_query: Parsed query object from Gemini API
        
    Returns:
        True if valid, False otherwise
        
    Requirements: 1.4
    """
    required_fields = [
        'original_query',
        'intent',
        'topic',
        'category',
        'time_range',
        'quantity',
        'jurisdictions',
        'keywords'
    ]
    
    # Check all required fields are present
    for field in required_fields:
        if field not in structured_query:
            return False
    
    # Validate category is one of the valid categories
    if structured_query['category'] not in FINTECH_CATEGORIES:
        return False
    
    # Validate jurisdictions are valid
    for jurisdiction in structured_query.get('jurisdictions', []):
        if jurisdiction not in JURISDICTIONS:
            return False
    
    # Validate quantity is a positive integer
    try:
        quantity = int(structured_query['quantity'])
        if quantity <= 0:
            return False
    except (ValueError, TypeError):
        return False
    
    return True


def _create_default_structured_query(query: str) -> Dict[str, Any]:
    """
    Create a default structured query when API parsing fails.
    
    Args:
        query: Original user query string
        
    Returns:
        Default structured query object
        
    Requirements: 1.5 (graceful error handling)
    """
    return {
        'original_query': query,
        'intent': 'gather financial intelligence',
        'topic': query,
        'category': 'regulatory',
        'time_range': 'recent',
        'quantity': 5,
        'jurisdictions': [],
        'keywords': query.split()
    }
