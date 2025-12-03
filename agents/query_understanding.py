"""
Query Understanding Agent

This agent parses natural language queries into structured format using the Gemini API.
It extracts intent, topic, category, time range, quantity, jurisdictions, and keywords
from user queries about financial regulations and compliance.

Requirements: 1.1, 1.2, 1.3, 1.4, 1.5
"""

import json
import os
import time
from typing import Dict, Any
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from config.prompts import QUERY_UNDERSTANDING_PROMPT
from config.fintech_config import FINTECH_CATEGORIES, JURISDICTIONS, MAX_RETRIES, BACKOFF_FACTOR
from workflow import FintechAgentState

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
        state['errors'].append({
            'timestamp': time.time(),
            'agent': 'query_understanding',
            'error': 'Empty query provided',
            'context': {}
        })
        return state
    
    # Initialize Gemini API client
    api_key = os.getenv('GOOGLE_API_KEY')
    if not api_key:
        state['errors'].append({
            'timestamp': time.time(),
            'agent': 'query_understanding',
            'error': 'GOOGLE_API_KEY not found in environment',
            'context': {}
        })
        return state
    
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=api_key,
        temperature=0.1  # Low temperature for consistent parsing
    )
    
    # Format the prompt
    prompt = QUERY_UNDERSTANDING_PROMPT.format(query=query)
    
    # Retry logic for API calls
    for attempt in range(MAX_RETRIES):
        try:
            # Call Gemini API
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
            
            # Update state with parsed information
            state['structured_query'] = structured_query
            state['category'] = structured_query.get('category', 'regulatory')
            state['jurisdictions'] = structured_query.get('jurisdictions', [])
            
            # Success - break retry loop
            break
            
        except json.JSONDecodeError as e:
            error_msg = f"Failed to parse JSON response from Gemini API: {str(e)}"
            if attempt < MAX_RETRIES - 1:
                # Retry with exponential backoff
                wait_time = BACKOFF_FACTOR ** attempt
                time.sleep(wait_time)
                state['retry_count'] = state.get('retry_count', 0) + 1
            else:
                # Final attempt failed
                state['errors'].append({
                    'timestamp': time.time(),
                    'agent': 'query_understanding',
                    'error': error_msg,
                    'context': {'response': response_text if 'response_text' in locals() else 'No response'}
                })
                # Set default structured query
                state['structured_query'] = _create_default_structured_query(query)
                state['category'] = 'regulatory'
                state['jurisdictions'] = []
                
        except Exception as e:
            error_msg = f"Gemini API error: {str(e)}"
            if attempt < MAX_RETRIES - 1:
                # Retry with exponential backoff
                wait_time = BACKOFF_FACTOR ** attempt
                time.sleep(wait_time)
                state['retry_count'] = state.get('retry_count', 0) + 1
            else:
                # Final attempt failed
                state['errors'].append({
                    'timestamp': time.time(),
                    'agent': 'query_understanding',
                    'error': error_msg,
                    'context': {'attempt': attempt + 1}
                })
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
