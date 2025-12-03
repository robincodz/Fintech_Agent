"""
Source Prioritization Agent

This agent assigns credibility scores to search results based on their source domain,
sorts them by credibility, and selects the top N results based on the original query
quantity. This ensures that official regulatory sources and trusted news outlets are
prioritized over less authoritative sources.

Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6
"""

from typing import List, Dict
from workflow import FintechAgentState
from config.fintech_config import TRUSTED_SOURCES, CREDIBILITY_SCORES


def source_prioritization_agent(state: FintechAgentState) -> FintechAgentState:
    """
    Prioritize search results by source credibility.
    
    This agent assigns credibility scores to each search result based on its
    source domain, sorts results by credibility score in descending order,
    and selects the top N results based on the original query quantity.
    
    Args:
        state: Current workflow state containing raw_search_results
        
    Returns:
        Updated state with prioritized_results populated
        
    Requirements:
        - 4.1: Assign credibility score based on source domain
        - 4.2: Tier-1 sources get score of 10
        - 4.3: Tier-2 sources get score of 7
        - 4.4: Tier-3 sources get score of 5
        - 4.5: Unlisted sources get score of 1
        - 4.6: Sort results by credibility score descending
    """
    raw_results = state.get('raw_search_results', [])
    structured_query = state.get('structured_query', {})
    
    if not raw_results:
        # No results to prioritize
        state['prioritized_results'] = []
        return state
    
    # Assign credibility scores to all results (Requirements 4.1-4.5)
    scored_results = []
    for result in raw_results:
        # Create a copy to avoid modifying original
        scored_result = result.copy()
        
        # Assign credibility score based on source domain
        source_domain = result.get('source_domain', '')
        credibility_score = _get_credibility_score(source_domain)
        scored_result['credibility_score'] = credibility_score
        
        scored_results.append(scored_result)
    
    # Sort by credibility score descending (Requirement 4.6)
    sorted_results = sorted(
        scored_results,
        key=lambda x: x['credibility_score'],
        reverse=True
    )
    
    # Select top N results based on original query quantity
    # Default to all results if quantity not specified
    quantity = structured_query.get('quantity', len(sorted_results))
    prioritized_results = sorted_results[:quantity] if quantity > 0 else sorted_results
    
    # Update state with prioritized results
    state['prioritized_results'] = prioritized_results
    
    return state


def _get_credibility_score(source_domain: str) -> int:
    """
    Determine credibility score for a source domain.
    
    Args:
        source_domain: Domain name of the source (e.g., 'sec.gov')
        
    Returns:
        Credibility score: 10 (Tier-1), 7 (Tier-2), 5 (Tier-3), or 1 (Other)
        
    Requirements: 4.1, 4.2, 4.3, 4.4, 4.5
    """
    if not source_domain:
        return CREDIBILITY_SCORES['other']
    
    # Normalize domain to lowercase for comparison
    domain_lower = source_domain.lower()
    
    # Check Tier-1 sources (Requirement 4.2)
    if domain_lower in TRUSTED_SOURCES['tier_1']:
        return CREDIBILITY_SCORES['tier_1']
    
    # Check Tier-2 sources (Requirement 4.3)
    if domain_lower in TRUSTED_SOURCES['tier_2']:
        return CREDIBILITY_SCORES['tier_2']
    
    # Check Tier-3 sources (Requirement 4.4)
    if domain_lower in TRUSTED_SOURCES['tier_3']:
        return CREDIBILITY_SCORES['tier_3']
    
    # Unlisted sources (Requirement 4.5)
    return CREDIBILITY_SCORES['other']
