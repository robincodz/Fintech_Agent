"""
Unit tests for Intelligence Analysis Agent

These tests verify that the intelligence analysis agent correctly identifies
critical alerts, extracts action items, and consolidates information.
"""

import pytest
from agents.intelligence_analysis import (
    intelligence_analysis_agent,
    _validate_critical_alerts,
    _fallback_analysis,
    _determine_severity
)
from workflow import FintechAgentState


def test_fallback_analysis_with_deadline():
    """Test fallback analysis identifies compliance deadlines"""
    extracted_intel = [
        {
            'url': 'https://sec.gov/test',
            'title': 'Test Article',
            'source_domain': 'sec.gov',
            'credibility_score': 10,
            'regulatory_body': 'SEC',
            'jurisdiction': 'US',
            'effective_date': '2024-06-01',
            'compliance_deadline': '2024-12-31',
            'entities_affected': ['banks', 'fintechs'],
            'key_requirements': ['Implement new reporting', 'Update systems'],
            'penalties': None,
            'operational_changes': ['Hire compliance officer'],
            'cost_implications': 'High',
            'related_regulations': []
        }
    ]
    
    alerts, actions = _fallback_analysis(extracted_intel)
    
    # Should identify compliance deadline
    assert len(alerts) >= 1
    deadline_alert = next((a for a in alerts if a['type'] == 'compliance_deadline'), None)
    assert deadline_alert is not None
    assert deadline_alert['deadline'] == '2024-12-31'
    assert deadline_alert['source_urls'] == ['https://sec.gov/test']
    
    # Should extract action items
    assert len(actions) >= 2
    assert 'Implement new reporting' in actions
    assert 'Update systems' in actions


def test_fallback_analysis_with_penalties():
    """Test fallback analysis identifies enforcement actions"""
    extracted_intel = [
        {
            'url': 'https://fca.org.uk/test',
            'title': 'Enforcement Action',
            'source_domain': 'fca.org.uk',
            'credibility_score': 10,
            'regulatory_body': 'FCA',
            'jurisdiction': 'UK',
            'effective_date': None,
            'compliance_deadline': None,
            'entities_affected': ['banks'],
            'key_requirements': [],
            'penalties': 'Fine of £1 million for non-compliance',
            'operational_changes': [],
            'cost_implications': None,
            'related_regulations': []
        }
    ]
    
    alerts, actions = _fallback_analysis(extracted_intel)
    
    # Should identify enforcement action
    assert len(alerts) >= 1
    enforcement_alert = next((a for a in alerts if a['type'] == 'enforcement_action'), None)
    assert enforcement_alert is not None
    assert 'Fine of £1 million' in enforcement_alert['description']
    assert enforcement_alert['severity'] == 'high'


def test_fallback_analysis_consolidates_duplicates():
    """Test that fallback analysis consolidates duplicate information"""
    extracted_intel = [
        {
            'url': 'https://sec.gov/test1',
            'title': 'Article 1',
            'source_domain': 'sec.gov',
            'credibility_score': 10,
            'regulatory_body': 'SEC',
            'jurisdiction': 'US',
            'effective_date': None,
            'compliance_deadline': '2024-12-31',
            'entities_affected': [],
            'key_requirements': ['Implement reporting'],
            'penalties': None,
            'operational_changes': [],
            'cost_implications': None,
            'related_regulations': []
        },
        {
            'url': 'https://bloomberg.com/test2',
            'title': 'Article 2',
            'source_domain': 'bloomberg.com',
            'credibility_score': 7,
            'regulatory_body': 'SEC',
            'jurisdiction': 'US',
            'effective_date': None,
            'compliance_deadline': '2024-12-31',  # Same deadline
            'entities_affected': [],
            'key_requirements': ['Implement reporting'],  # Same requirement
            'penalties': None,
            'operational_changes': [],
            'cost_implications': None,
            'related_regulations': []
        }
    ]
    
    alerts, actions = _fallback_analysis(extracted_intel)
    
    # Should only have one alert for the duplicate deadline
    deadline_alerts = [a for a in alerts if a['type'] == 'compliance_deadline']
    assert len(deadline_alerts) == 1
    
    # Should only have one action item for the duplicate requirement
    assert actions.count('Implement reporting') == 1


def test_validate_critical_alerts():
    """Test that critical alerts are properly validated"""
    alerts = [
        {
            'type': 'compliance_deadline',
            'description': 'Test deadline',
            'deadline': '2024-12-31',
            'severity': 'high',
            'source_urls': ['https://sec.gov/test']
        },
        {
            'type': 'invalid_type',  # Invalid type
            'description': 'Test alert',
            'deadline': None,
            'severity': 'invalid_severity',  # Invalid severity
            'source_urls': 'not_a_list'  # Invalid format
        },
        {
            'type': 'enforcement_action',
            'description': '',  # Empty description - should be filtered
            'deadline': None,
            'severity': 'medium',
            'source_urls': []
        }
    ]
    
    validated = _validate_critical_alerts(alerts)
    
    # Should have 2 alerts (one valid, one corrected)
    assert len(validated) == 2
    
    # First alert should be unchanged
    assert validated[0]['type'] == 'compliance_deadline'
    assert validated[0]['severity'] == 'high'
    
    # Second alert should be corrected
    assert validated[1]['type'] == 'breaking_change'  # Corrected from invalid
    assert validated[1]['severity'] == 'medium'  # Corrected from invalid
    assert isinstance(validated[1]['source_urls'], list)


def test_determine_severity_high():
    """Test severity determination for near-term deadlines"""
    from datetime import datetime, timedelta
    
    # Deadline in 15 days
    near_deadline = (datetime.now() + timedelta(days=15)).isoformat()
    assert _determine_severity(near_deadline) == 'high'


def test_determine_severity_medium():
    """Test severity determination for medium-term deadlines"""
    from datetime import datetime, timedelta
    
    # Deadline in 60 days
    medium_deadline = (datetime.now() + timedelta(days=60)).isoformat()
    assert _determine_severity(medium_deadline) == 'medium'


def test_determine_severity_low():
    """Test severity determination for long-term deadlines"""
    from datetime import datetime, timedelta
    
    # Deadline in 180 days
    far_deadline = (datetime.now() + timedelta(days=180)).isoformat()
    assert _determine_severity(far_deadline) == 'low'


def test_determine_severity_invalid():
    """Test severity determination with invalid deadline"""
    assert _determine_severity(None) == 'medium'
    assert _determine_severity('invalid-date') == 'medium'
    assert _determine_severity('') == 'medium'


def test_intelligence_analysis_empty_intel():
    """Test that empty intelligence is handled gracefully"""
    state = {
        'extracted_intel': [],
        'structured_query': {'original_query': 'test query'},
        'query': 'test query',
        'errors': []
    }
    
    result_state = intelligence_analysis_agent(state)
    
    assert result_state['critical_alerts'] == []
    assert result_state['action_items'] == []


def test_intelligence_analysis_preserves_state():
    """Test that agent preserves other state fields"""
    state = {
        'query': 'test query',
        'extracted_intel': [],
        'structured_query': {'original_query': 'test query'},
        'category': 'regulatory',
        'jurisdictions': ['US'],
        'errors': []
    }
    
    result_state = intelligence_analysis_agent(state)
    
    # Verify original state is preserved
    assert result_state['query'] == 'test query'
    assert result_state['category'] == 'regulatory'
    assert result_state['jurisdictions'] == ['US']


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
