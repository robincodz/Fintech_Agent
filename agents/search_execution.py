"""
Search Execution Agent

This agent executes web searches using the Google Custom Search API for each
generated search query. It retrieves results, deduplicates by URL, and handles
API errors gracefully to ensure the workflow continues even if some searches fail.

Requirements: 3.1, 3.2, 3.3, 3.4, 3.5
"""

from typing import List, Dict, Set
from workflow import FintechAgentState
from utils.google_search import GoogleSearchClient
from utils import log_error
from config.fintech_config import RESULTS_PER_QUERY


def search_execution_agent(state: FintechAgentState) -> FintechAgentState:
    """
    Execute web searches and retrieve results.
    
    This agent takes a list of search queries and executes each one using the
    Google Custom Search API. It retrieves the top 10 results per query,
    deduplicates by URL, and handles errors gracefully.
    
    Args:
        state: Current workflow state containing search_queries
        
    Returns:
        Updated state with raw_search_results populated
        
    Requirements:
        - 3.1: Execute each search query using Custom Search API
        - 3.2: Retrieve top 10 results with title, URL, snippet, publish_date, source_domain
        - 3.3: Deduplicate results by URL
        - 3.4: Handle API errors and continue with remaining queries
        - 3.5: Output list of search results with metadata
    """
    search_queries = state.get('search_queries', [])
    errors = state.get('errors', [])
    
    if not search_queries:
        # No queries to execute
        state['raw_search_results'] = []
        return state
    
    # Initialize Google Search client
    try:
        search_client = GoogleSearchClient()
    except ValueError as e:
        # API credentials not configured
        error_entry = log_error(
            e,
            context={'error': 'Search API credentials not configured'},
            agent_name='search_execution'
        )
        errors.append(error_entry)
        state['errors'] = errors
        state['raw_search_results'] = []
        return state
    
    # Track seen URLs for deduplication (Requirement 3.3)
    seen_urls: Set[str] = set()
    all_results: List[Dict] = []
    
    # Execute each search query (Requirement 3.1)
    for query in search_queries:
        try:
            # Execute search and retrieve top 10 results (Requirement 3.2)
            results = search_client.search(
                query=query,
                num_results=RESULTS_PER_QUERY
            )
            
            # Process and deduplicate results
            for result in results:
                url = result.get('url', '')
                
                # Skip if URL is empty or already seen (Requirement 3.3)
                if not url or url in seen_urls:
                    continue
                
                # Add to seen URLs
                seen_urls.add(url)
                
                # Validate result has all required fields (Requirement 3.2)
                if _validate_result(result):
                    all_results.append(result)
            
        except Exception as e:
            # Handle API errors gracefully and continue (Requirement 3.4)
            error_entry = log_error(
                e,
                context={'query': query, 'error': 'Search execution failed'},
                agent_name='search_execution'
            )
            errors.append(error_entry)
            # Continue with remaining queries
            continue
    
    # Update state with results and errors (Requirement 3.5)
    state['raw_search_results'] = all_results
    state['errors'] = errors
    
    return state


def _validate_result(result: Dict) -> bool:
    """
    Validate that a search result contains all required fields.
    
    Args:
        result: Search result dictionary
        
    Returns:
        True if result has all required fields, False otherwise
        
    Requirements: 3.2, 3.5
    """
    required_fields = ['title', 'url', 'snippet', 'source_domain', 'publish_date']
    
    for field in required_fields:
        if field not in result:
            return False
    
    # Ensure critical fields are not empty
    if not result.get('url') or not result.get('title'):
        return False
    
    return True
