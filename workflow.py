"""
Fintech Intelligence Agent Workflow
State management and LangGraph orchestration
"""

from typing import TypedDict, List, Optional, Literal


class FintechAgentState(TypedDict):
    """
    Shared state object that flows through all agents in the workflow.
    
    This state maintains all information gathered and processed throughout
    the intelligence gathering pipeline, from initial query to final report delivery.
    
    Requirements: 12.1, 12.4
    """
    
    # Input
    query: str
    
    # Query Understanding Phase
    structured_query: dict
    category: str
    jurisdictions: List[str]
    
    # Search Phase
    search_queries: List[str]
    raw_search_results: List[dict]
    prioritized_results: List[dict]
    
    # Extraction Phase
    extracted_intel: List[dict]
    
    # Analysis Phase
    critical_alerts: List[dict]
    action_items: List[str]
    
    # Report Phase
    report: str
    verified_report: str
    confidence_score: float
    issues_found: List[str]
    needs_human_review: bool
    
    # Delivery Phase
    email_sent: bool
    
    # Error Handling
    errors: List[str]
    retry_count: int


def should_search_more(state: FintechAgentState) -> Literal["search_more", "proceed_to_extraction"]:
    """
    Determine if additional searches are needed based on quality threshold.
    
    For regulatory and AI/ML queries, we require at least 2 Tier-1 sources
    to ensure high-quality, authoritative information. If this threshold
    is not met and we haven't exceeded retry limits, trigger additional searches.
    
    Requirements: 4.7
    
    Args:
        state: Current workflow state containing prioritized results and metadata
        
    Returns:
        "search_more" if additional searches needed and retries available
        "proceed_to_extraction" otherwise
    """
    # Get prioritized results from state
    results = state.get('prioritized_results', [])
    category = state.get('category', '')
    retry_count = state.get('retry_count', 0)
    
    # Count Tier-1 sources (credibility score of 10)
    tier_1_count = sum(1 for r in results if r.get('credibility_score', 0) == 10)
    
    # Check if category is regulatory or ai_ml and Tier-1 source count < 2
    if category in ['regulatory', 'ai_ml'] and tier_1_count < 2:
        # Return "search_more" if retry_count < 2, else "proceed_to_extraction"
        if retry_count < 2:
            return "search_more"
    
    return "proceed_to_extraction"
