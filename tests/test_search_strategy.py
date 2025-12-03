"""
Unit tests for Search Strategy Agent

Tests the search query generation functionality to ensure it meets requirements.
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agents.search_strategy import search_strategy_agent
from workflow import FintechAgentState


def test_basic_query_generation():
    """Test basic search query generation with minimal input."""
    state: FintechAgentState = {
        'query': 'SEC crypto regulations',
        'structured_query': {
            'original_query': 'SEC crypto regulations',
            'intent': 'gather intelligence',
            'topic': 'SEC crypto regulations',
            'category': 'regulatory',
            'time_range': '2024',
            'quantity': 5,
            'jurisdictions': ['US'],
            'keywords': ['SEC', 'crypto', 'regulations']
        },
        'category': 'regulatory',
        'jurisdictions': ['US'],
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
    
    result = search_strategy_agent(state)
    
    # Requirement 2.1: Should generate between 2-5 queries
    assert len(result['search_queries']) >= 2, f"Expected at least 2 queries, got {len(result['search_queries'])}"
    assert len(result['search_queries']) <= 5, f"Expected at most 5 queries, got {len(result['search_queries'])}"
    
    # Requirement 2.5: All queries should be unique
    assert len(result['search_queries']) == len(set(result['search_queries'])), "Queries are not unique"
    
    # Requirement 2.4: Should include base query with topic and time range
    base_query_found = any('SEC crypto regulations' in q and '2024' in q for q in result['search_queries'])
    assert base_query_found, "Base query with topic and time range not found"
    
    print("✓ Basic query generation test passed")
    print(f"  Generated {len(result['search_queries'])} queries:")
    for i, q in enumerate(result['search_queries'], 1):
        print(f"    {i}. {q}")


def test_jurisdiction_specific_queries():
    """Test that jurisdiction-specific queries are generated."""
    state: FintechAgentState = {
        'query': 'AI regulations',
        'structured_query': {
            'original_query': 'AI regulations in US and EU',
            'intent': 'gather intelligence',
            'topic': 'AI regulations',
            'category': 'ai_ml',
            'time_range': 'recent',
            'quantity': 5,
            'jurisdictions': ['US', 'EU'],
            'keywords': ['AI', 'regulations']
        },
        'category': 'ai_ml',
        'jurisdictions': ['US', 'EU'],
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
    
    result = search_strategy_agent(state)
    
    # Requirement 2.2: Should create jurisdiction-specific queries
    us_query_found = any('SEC' in q or 'US' in q for q in result['search_queries'])
    eu_query_found = any('EBA' in q or 'ESMA' in q or 'EU' in q for q in result['search_queries'])
    
    assert us_query_found, "US jurisdiction-specific query not found"
    assert eu_query_found, "EU jurisdiction-specific query not found"
    
    print("✓ Jurisdiction-specific query test passed")
    print(f"  Generated {len(result['search_queries'])} queries:")
    for i, q in enumerate(result['search_queries'], 1):
        print(f"    {i}. {q}")


def test_regulatory_category_queries():
    """Test that regulatory categories include regulatory-focused queries."""
    state: FintechAgentState = {
        'query': 'banking compliance',
        'structured_query': {
            'original_query': 'banking compliance updates',
            'intent': 'gather intelligence',
            'topic': 'banking compliance',
            'category': 'regulatory',
            'time_range': '2024',
            'quantity': 5,
            'jurisdictions': [],
            'keywords': ['banking', 'compliance']
        },
        'category': 'regulatory',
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
    
    result = search_strategy_agent(state)
    
    # Requirement 2.3: Should include regulatory-focused queries for regulatory category
    regulatory_query_found = any('regulatory' in q.lower() for q in result['search_queries'])
    assert regulatory_query_found, "Regulatory-focused query not found for regulatory category"
    
    print("✓ Regulatory category query test passed")
    print(f"  Generated {len(result['search_queries'])} queries:")
    for i, q in enumerate(result['search_queries'], 1):
        print(f"    {i}. {q}")


def test_query_uniqueness():
    """Test that all generated queries are unique."""
    state: FintechAgentState = {
        'query': 'crypto regulations',
        'structured_query': {
            'original_query': 'crypto regulations',
            'intent': 'gather intelligence',
            'topic': 'crypto',
            'category': 'crypto_blockchain',
            'time_range': '2024',
            'quantity': 5,
            'jurisdictions': ['US', 'UK', 'Singapore'],
            'keywords': ['crypto', 'blockchain']
        },
        'category': 'crypto_blockchain',
        'jurisdictions': ['US', 'UK', 'Singapore'],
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
    
    result = search_strategy_agent(state)
    
    # Requirement 2.5: All queries must be unique
    queries = result['search_queries']
    unique_queries = set(queries)
    
    assert len(queries) == len(unique_queries), f"Found duplicate queries: {len(queries)} total, {len(unique_queries)} unique"
    
    print("✓ Query uniqueness test passed")
    print(f"  All {len(result['search_queries'])} queries are unique")


if __name__ == '__main__':
    print("Running Search Strategy Agent Tests\n")
    print("=" * 60)
    
    try:
        test_basic_query_generation()
        print()
        test_jurisdiction_specific_queries()
        print()
        test_regulatory_category_queries()
        print()
        test_query_uniqueness()
        print()
        print("=" * 60)
        print("✓ All tests passed!")
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
