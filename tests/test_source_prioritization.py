"""
Unit tests for Source Prioritization Agent

These tests verify that the source prioritization agent correctly assigns
credibility scores, sorts results, and selects top N results.
"""

import pytest
from agents.source_prioritization import source_prioritization_agent, _get_credibility_score
from workflow import FintechAgentState


def test_credibility_score_tier1():
    """Test that Tier-1 sources receive score of 10"""
    assert _get_credibility_score('sec.gov') == 10
    assert _get_credibility_score('fca.org.uk') == 10
    assert _get_credibility_score('eba.europa.eu') == 10
    assert _get_credibility_score('mas.gov.sg') == 10


def test_credibility_score_tier2():
    """Test that Tier-2 sources receive score of 7"""
    assert _get_credibility_score('bloomberg.com') == 7
    assert _get_credibility_score('reuters.com') == 7
    assert _get_credibility_score('wsj.com') == 7
    assert _get_credibility_score('ft.com') == 7


def test_credibility_score_tier3():
    """Test that Tier-3 sources receive score of 5"""
    assert _get_credibility_score('lexology.com') == 5
    assert _get_credibility_score('pwc.com') == 5
    assert _get_credibility_score('deloitte.com') == 5


def test_credibility_score_other():
    """Test that unlisted sources receive score of 1"""
    assert _get_credibility_score('example.com') == 1
    assert _get_credibility_score('unknown-blog.com') == 1
    assert _get_credibility_score('random-site.org') == 1


def test_credibility_score_case_insensitive():
    """Test that domain matching is case-insensitive"""
    assert _get_credibility_score('SEC.GOV') == 10
    assert _get_credibility_score('Bloomberg.COM') == 7
    assert _get_credibility_score('LEXOLOGY.COM') == 5


def test_credibility_score_empty_domain():
    """Test that empty domain returns score of 1"""
    assert _get_credibility_score('') == 1
    assert _get_credibility_score(None) == 1


def test_source_prioritization_sorting():
    """Test that results are sorted by credibility score descending"""
    state = {
        'raw_search_results': [
            {
                'title': 'Article 1',
                'url': 'https://example.com/1',
                'snippet': 'Test snippet 1',
                'source_domain': 'example.com',
                'publish_date': '2024-01-01'
            },
            {
                'title': 'Article 2',
                'url': 'https://sec.gov/2',
                'snippet': 'Test snippet 2',
                'source_domain': 'sec.gov',
                'publish_date': '2024-01-02'
            },
            {
                'title': 'Article 3',
                'url': 'https://bloomberg.com/3',
                'snippet': 'Test snippet 3',
                'source_domain': 'bloomberg.com',
                'publish_date': '2024-01-03'
            },
            {
                'title': 'Article 4',
                'url': 'https://pwc.com/4',
                'snippet': 'Test snippet 4',
                'source_domain': 'pwc.com',
                'publish_date': '2024-01-04'
            }
        ],
        'structured_query': {'quantity': 10},
        'errors': []
    }
    
    result_state = source_prioritization_agent(state)
    prioritized = result_state['prioritized_results']
    
    # Verify sorting: sec.gov (10) > bloomberg.com (7) > pwc.com (5) > example.com (1)
    assert len(prioritized) == 4
    assert prioritized[0]['source_domain'] == 'sec.gov'
    assert prioritized[0]['credibility_score'] == 10
    assert prioritized[1]['source_domain'] == 'bloomberg.com'
    assert prioritized[1]['credibility_score'] == 7
    assert prioritized[2]['source_domain'] == 'pwc.com'
    assert prioritized[2]['credibility_score'] == 5
    assert prioritized[3]['source_domain'] == 'example.com'
    assert prioritized[3]['credibility_score'] == 1


def test_source_prioritization_quantity_limit():
    """Test that only top N results are selected based on quantity"""
    state = {
        'raw_search_results': [
            {'title': 'A1', 'url': 'https://sec.gov/1', 'snippet': 'S1', 
             'source_domain': 'sec.gov', 'publish_date': '2024-01-01'},
            {'title': 'A2', 'url': 'https://fca.org.uk/2', 'snippet': 'S2',
             'source_domain': 'fca.org.uk', 'publish_date': '2024-01-02'},
            {'title': 'A3', 'url': 'https://bloomberg.com/3', 'snippet': 'S3',
             'source_domain': 'bloomberg.com', 'publish_date': '2024-01-03'},
            {'title': 'A4', 'url': 'https://example.com/4', 'snippet': 'S4',
             'source_domain': 'example.com', 'publish_date': '2024-01-04'}
        ],
        'structured_query': {'quantity': 2},
        'errors': []
    }
    
    result_state = source_prioritization_agent(state)
    prioritized = result_state['prioritized_results']
    
    # Should only return top 2 results
    assert len(prioritized) == 2
    assert prioritized[0]['source_domain'] in ['sec.gov', 'fca.org.uk']
    assert prioritized[1]['source_domain'] in ['sec.gov', 'fca.org.uk']


def test_source_prioritization_empty_results():
    """Test that empty results are handled gracefully"""
    state = {
        'raw_search_results': [],
        'structured_query': {'quantity': 5},
        'errors': []
    }
    
    result_state = source_prioritization_agent(state)
    
    assert result_state['prioritized_results'] == []


def test_source_prioritization_preserves_metadata():
    """Test that all original metadata is preserved in prioritized results"""
    state = {
        'raw_search_results': [
            {
                'title': 'SEC Announcement',
                'url': 'https://sec.gov/news',
                'snippet': 'Important regulatory update',
                'source_domain': 'sec.gov',
                'publish_date': '2024-01-15'
            }
        ],
        'structured_query': {'quantity': 10},
        'errors': []
    }
    
    result_state = source_prioritization_agent(state)
    prioritized = result_state['prioritized_results']
    
    assert len(prioritized) == 1
    result = prioritized[0]
    
    # Verify all original fields are preserved
    assert result['title'] == 'SEC Announcement'
    assert result['url'] == 'https://sec.gov/news'
    assert result['snippet'] == 'Important regulatory update'
    assert result['source_domain'] == 'sec.gov'
    assert result['publish_date'] == '2024-01-15'
    
    # Verify credibility score was added
    assert result['credibility_score'] == 10


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
