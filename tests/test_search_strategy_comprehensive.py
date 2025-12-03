"""
Comprehensive tests for Search Strategy Agent

Additional tests to verify edge cases and requirement compliance.
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agents.search_strategy import search_strategy_agent
from workflow import FintechAgentState


def test_multiple_jurisdictions():
    """Test query generation with multiple jurisdictions."""
    state: FintechAgentState = {
        'query': 'fintech regulations',
        'structured_query': {
            'original_query': 'fintech regulations across US, EU, UK, Singapore',
            'intent': 'gather intelligence',
            'topic': 'fintech regulations',
            'category': 'regulatory',
            'time_range': '2024',
            'quantity': 5,
            'jurisdictions': ['US', 'EU', 'UK', 'Singapore'],
            'keywords': ['fintech', 'regulations']
        },
        'category': 'regulatory',
        'jurisdictions': ['US', 'EU', 'UK', 'Singapore'],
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
    
    # Should generate queries for each jurisdiction
    queries_str = ' '.join(result['search_queries'])
    
    # Check that at least some jurisdictions are represented
    jurisdiction_found = (
        'SEC' in queries_str or 'US' in queries_str or
        'EBA' in queries_str or 'ESMA' in queries_str or 'EU' in queries_str or
        'FCA' in queries_str or 'UK' in queries_str or
        'MAS' in queries_str or 'Singapore' in queries_str
    )
    
    assert jurisdiction_found, "No jurisdiction-specific queries found"
    assert len(result['search_queries']) >= 2, "Should generate at least 2 queries"
    assert len(result['search_queries']) <= 5, "Should generate at most 5 queries"
    
    print("✓ Multiple jurisdictions test passed")
    print(f"  Generated {len(result['search_queries'])} queries for 4 jurisdictions")


def test_no_jurisdictions():
    """Test query generation without jurisdictions."""
    state: FintechAgentState = {
        'query': 'banking trends',
        'structured_query': {
            'original_query': 'banking trends',
            'intent': 'gather intelligence',
            'topic': 'banking trends',
            'category': 'banking',
            'time_range': '2024',
            'quantity': 5,
            'jurisdictions': [],
            'keywords': ['banking', 'trends']
        },
        'category': 'banking',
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
    
    # Should still generate queries even without jurisdictions
    assert len(result['search_queries']) >= 2, "Should generate at least 2 queries"
    assert len(result['search_queries']) <= 5, "Should generate at most 5 queries"
    
    # Should include base query
    base_found = any('banking trends' in q and '2024' in q for q in result['search_queries'])
    assert base_found, "Base query not found"
    
    print("✓ No jurisdictions test passed")
    print(f"  Generated {len(result['search_queries'])} queries without jurisdictions")


def test_ai_ml_category():
    """Test that ai_ml category generates regulatory queries."""
    state: FintechAgentState = {
        'query': 'AI in finance',
        'structured_query': {
            'original_query': 'AI regulations in finance',
            'intent': 'gather intelligence',
            'topic': 'AI in finance',
            'category': 'ai_ml',
            'time_range': '2024',
            'quantity': 5,
            'jurisdictions': ['US'],
            'keywords': ['AI', 'finance']
        },
        'category': 'ai_ml',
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
    
    # Requirement 2.3: ai_ml category should include regulatory queries
    regulatory_query_found = any('regulatory' in q.lower() for q in result['search_queries'])
    assert regulatory_query_found, "Regulatory query not found for ai_ml category"
    
    print("✓ AI/ML category test passed")
    print(f"  Generated {len(result['search_queries'])} queries with regulatory focus")


def test_empty_time_range():
    """Test query generation with empty time range."""
    state: FintechAgentState = {
        'query': 'crypto news',
        'structured_query': {
            'original_query': 'crypto news',
            'intent': 'gather intelligence',
            'topic': 'crypto news',
            'category': 'crypto_blockchain',
            'time_range': '',
            'quantity': 5,
            'jurisdictions': [],
            'keywords': ['crypto', 'news']
        },
        'category': 'crypto_blockchain',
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
    
    # Should still generate queries without time range
    assert len(result['search_queries']) >= 2, "Should generate at least 2 queries"
    assert len(result['search_queries']) <= 5, "Should generate at most 5 queries"
    
    # Should include base query with just topic
    base_found = any('crypto news' in q for q in result['search_queries'])
    assert base_found, "Base query not found"
    
    print("✓ Empty time range test passed")
    print(f"  Generated {len(result['search_queries'])} queries without time range")


def test_query_count_bounds():
    """Test that query count stays within bounds."""
    # Test with minimal input
    state: FintechAgentState = {
        'query': 'test',
        'structured_query': {
            'original_query': 'test',
            'intent': 'test',
            'topic': 'test',
            'category': 'legal',
            'time_range': '',
            'quantity': 5,
            'jurisdictions': [],
            'keywords': []
        },
        'category': 'legal',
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
    
    # Requirement 2.1: Must be between 2-5 queries
    assert len(result['search_queries']) >= 2, f"Expected at least 2 queries, got {len(result['search_queries'])}"
    assert len(result['search_queries']) <= 5, f"Expected at most 5 queries, got {len(result['search_queries'])}"
    
    print("✓ Query count bounds test passed")
    print(f"  Generated {len(result['search_queries'])} queries (within 2-5 range)")


if __name__ == '__main__':
    print("Running Comprehensive Search Strategy Agent Tests\n")
    print("=" * 60)
    
    try:
        test_multiple_jurisdictions()
        print()
        test_no_jurisdictions()
        print()
        test_ai_ml_category()
        print()
        test_empty_time_range()
        print()
        test_query_count_bounds()
        print()
        print("=" * 60)
        print("✓ All comprehensive tests passed!")
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
