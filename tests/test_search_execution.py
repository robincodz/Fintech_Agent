"""
Unit tests for Search Execution Agent

Tests the search execution functionality to ensure it meets requirements.
These tests verify the agent's ability to execute searches, handle errors,
and deduplicate results.

Requirements: 3.1, 3.2, 3.3, 3.4, 3.5
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agents.search_execution import search_execution_agent, _validate_result
from workflow import FintechAgentState


def test_validate_result_complete():
    """Test that validation accepts complete results."""
    result = {
        'title': 'SEC Announces New Crypto Rules',
        'url': 'https://sec.gov/news/press-release/2024-123',
        'snippet': 'The SEC announced new cryptocurrency regulations...',
        'source_domain': 'sec.gov',
        'publish_date': '2024-01-15'
    }
    
    assert _validate_result(result), "Valid result should pass validation"
    print("✓ Complete result validation test passed")


def test_validate_result_missing_fields():
    """Test that validation rejects results with missing fields."""
    # Missing snippet
    result = {
        'title': 'SEC Announces New Crypto Rules',
        'url': 'https://sec.gov/news/press-release/2024-123',
        'source_domain': 'sec.gov',
        'publish_date': '2024-01-15'
    }
    
    assert not _validate_result(result), "Result missing snippet should fail validation"
    print("✓ Missing fields validation test passed")


def test_validate_result_empty_url():
    """Test that validation rejects results with empty URL."""
    result = {
        'title': 'SEC Announces New Crypto Rules',
        'url': '',
        'snippet': 'The SEC announced new cryptocurrency regulations...',
        'source_domain': 'sec.gov',
        'publish_date': '2024-01-15'
    }
    
    assert not _validate_result(result), "Result with empty URL should fail validation"
    print("✓ Empty URL validation test passed")


def test_validate_result_empty_title():
    """Test that validation rejects results with empty title."""
    result = {
        'title': '',
        'url': 'https://sec.gov/news/press-release/2024-123',
        'snippet': 'The SEC announced new cryptocurrency regulations...',
        'source_domain': 'sec.gov',
        'publish_date': '2024-01-15'
    }
    
    assert not _validate_result(result), "Result with empty title should fail validation"
    print("✓ Empty title validation test passed")


def test_empty_search_queries():
    """Test handling of empty search queries list."""
    state: FintechAgentState = {
        'query': 'test query',
        'structured_query': {},
        'category': 'regulatory',
        'jurisdictions': [],
        'search_queries': [],  # Empty list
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
    
    result = search_execution_agent(state)
    
    # Should return empty results without error
    assert result['raw_search_results'] == [], "Should return empty results for empty queries"
    assert len(result['errors']) == 0, "Should not generate errors for empty queries"
    
    print("✓ Empty search queries test passed")


def test_missing_api_credentials():
    """Test handling of missing API credentials."""
    # Temporarily clear environment variables
    import os
    original_api_key = os.environ.get('GOOGLE_SEARCH_API_KEY')
    original_engine_id = os.environ.get('GOOGLE_SEARCH_ENGINE_ID')
    
    try:
        # Clear credentials
        if 'GOOGLE_SEARCH_API_KEY' in os.environ:
            del os.environ['GOOGLE_SEARCH_API_KEY']
        if 'GOOGLE_SEARCH_ENGINE_ID' in os.environ:
            del os.environ['GOOGLE_SEARCH_ENGINE_ID']
        
        state: FintechAgentState = {
            'query': 'test query',
            'structured_query': {},
            'category': 'regulatory',
            'jurisdictions': [],
            'search_queries': ['test query'],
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
        
        result = search_execution_agent(state)
        
        # Should handle missing credentials gracefully (Requirement 3.4)
        assert len(result['errors']) > 0, "Should record error for missing credentials"
        assert result['raw_search_results'] == [], "Should return empty results when credentials missing"
        # Check for error in the structured error format
        error_entry = result['errors'][0]
        assert isinstance(error_entry, dict), "Error should be a dictionary"
        assert 'error_message' in error_entry or 'error' in error_entry, "Error should have error_message or error field"
        
        print("✓ Missing API credentials test passed")
        
    finally:
        # Restore original credentials
        if original_api_key:
            os.environ['GOOGLE_SEARCH_API_KEY'] = original_api_key
        if original_engine_id:
            os.environ['GOOGLE_SEARCH_ENGINE_ID'] = original_engine_id


def test_state_structure():
    """Test that agent properly updates state structure."""
    state: FintechAgentState = {
        'query': 'SEC crypto regulations',
        'structured_query': {},
        'category': 'regulatory',
        'jurisdictions': ['US'],
        'search_queries': ['SEC crypto regulations 2024'],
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
    
    result = search_execution_agent(state)
    
    # Verify state structure is maintained (Requirement 3.5)
    assert 'raw_search_results' in result, "State should contain raw_search_results"
    assert 'errors' in result, "State should contain errors"
    assert isinstance(result['raw_search_results'], list), "raw_search_results should be a list"
    assert isinstance(result['errors'], list), "errors should be a list"
    
    print("✓ State structure test passed")


if __name__ == '__main__':
    print("Running Search Execution Agent Tests\n")
    print("=" * 60)
    
    try:
        test_validate_result_complete()
        print()
        test_validate_result_missing_fields()
        print()
        test_validate_result_empty_url()
        print()
        test_validate_result_empty_title()
        print()
        test_empty_search_queries()
        print()
        test_missing_api_credentials()
        print()
        test_state_structure()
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
