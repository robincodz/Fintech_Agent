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


# Import all agent functions
from agents.query_understanding import query_understanding_agent
from agents.search_strategy import search_strategy_agent
from agents.search_execution import search_execution_agent
from agents.source_prioritization import source_prioritization_agent
from agents.content_extraction import content_extraction_agent
from agents.intelligence_analysis import intelligence_analysis_agent
from agents.report_generation import report_generation_agent
from agents.email_delivery import email_delivery_agent

# Import LangGraph components
from langgraph.graph import StateGraph, END


def create_workflow():
    """
    Create and compile the LangGraph workflow for the Fintech Intelligence Agent.
    
    This function sets up the complete agent workflow with all nodes and edges,
    including conditional routing for quality threshold checks.
    
    Requirements: 12.2, 12.3
    
    Returns:
        Compiled LangGraph workflow ready for execution
    """
    # Initialize the StateGraph with our state type
    workflow = StateGraph(FintechAgentState)
    
    # Add all agent nodes to the workflow
    workflow.add_node("query_understanding", query_understanding_agent)
    workflow.add_node("search_strategy", search_strategy_agent)
    workflow.add_node("search_execution", search_execution_agent)
    workflow.add_node("source_prioritization", source_prioritization_agent)
    workflow.add_node("content_extraction", content_extraction_agent)
    workflow.add_node("intelligence_analysis", intelligence_analysis_agent)
    workflow.add_node("report_generation", report_generation_agent)
    workflow.add_node("email_delivery", email_delivery_agent)
    
    # Set entry point
    workflow.set_entry_point("query_understanding")
    
    # Add edges connecting agents in sequence
    workflow.add_edge("query_understanding", "search_strategy")
    workflow.add_edge("search_strategy", "search_execution")
    workflow.add_edge("search_execution", "source_prioritization")
    
    # Add conditional edge for quality threshold check
    # If more searches needed, go back to search_strategy
    # Otherwise, proceed to content_extraction
    workflow.add_conditional_edges(
        "source_prioritization",
        should_search_more,
        {
            "search_more": "search_strategy",
            "proceed_to_extraction": "content_extraction"
        }
    )
    
    # Continue with the rest of the pipeline
    workflow.add_edge("content_extraction", "intelligence_analysis")
    workflow.add_edge("intelligence_analysis", "report_generation")
    
    # Connect report_generation directly to email_delivery (no fact-checking step)
    workflow.add_edge("report_generation", "email_delivery")
    
    # Set exit point after email_delivery
    workflow.add_edge("email_delivery", END)
    
    # Compile the workflow
    compiled_workflow = workflow.compile()
    
    return compiled_workflow


def run_workflow(query: str) -> FintechAgentState:
    """
    Execute the complete Fintech Intelligence Agent workflow.
    
    This is a convenience function that initializes the state with a query
    and runs the compiled workflow to completion.
    
    Args:
        query: User's natural language query about financial intelligence
        
    Returns:
        Final state after workflow completion
        
    Requirements: 12.2, 12.3, 12.4
    """
    # Initialize state with the query
    initial_state: FintechAgentState = {
        'query': query,
        'structured_query': {},
        'category': '',
        'jurisdictions': [],
        'search_queries': [],
        'raw_search_results': [],
        'prioritized_results': [],
        'extracted_intel': [],
        'critical_alerts': [],
        'action_items': [],
        'report': '',
        'verified_report': '',
        'confidence_score': 0.0,
        'issues_found': [],
        'needs_human_review': False,
        'email_sent': False,
        'errors': [],
        'retry_count': 0
    }
    
    # Create and run the workflow
    workflow = create_workflow()
    final_state = workflow.invoke(initial_state)
    
    return final_state
