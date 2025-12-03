"""
Unit tests for Email Delivery Agent

Tests the email delivery agent's ability to format and send intelligence reports
via email using SendGrid.
"""

import pytest
from unittest.mock import patch, MagicMock
from agents.email_delivery import email_delivery_agent
from workflow import FintechAgentState


def test_email_delivery_with_valid_report():
    """
    Test email delivery with a valid report.
    
    Validates that the agent successfully sends an email when provided with
    a complete report and all required data.
    
    Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6
    """
    # Create test state with sample data
    state: FintechAgentState = {
        'query': 'AI regulations in EU',
        'structured_query': {
            'original_query': 'AI regulations in EU',
            'intent': 'gather intelligence',
            'topic': 'AI regulations',
            'category': 'ai_ml',
            'time_range': 'recent',
            'quantity': 5,
            'jurisdictions': ['EU'],
            'keywords': ['AI', 'regulations', 'EU']
        },
        'category': 'ai_ml',
        'jurisdictions': ['EU'],
        'search_queries': [],
        'raw_search_results': [],
        'prioritized_results': [],
        'extracted_intel': [
            {
                'url': 'https://eba.europa.eu/ai-act',
                'title': 'EU AI Act Implementation Guidelines',
                'source_domain': 'eba.europa.eu',
                'credibility_score': 10,
                'regulatory_body': 'European Banking Authority',
                'jurisdiction': 'EU',
                'effective_date': '2024-08-01',
                'compliance_deadline': '2026-08-01',
                'entities_affected': ['banks', 'fintechs', 'AI providers'],
                'key_requirements': ['Risk assessment for AI systems'],
                'penalties': 'Up to €35 million',
                'operational_changes': ['Implement AI governance framework'],
                'cost_implications': 'Significant compliance costs expected',
                'related_regulations': ['GDPR', 'MiCA']
            }
        ],
        'critical_alerts': [
            {
                'type': 'compliance_deadline',
                'description': 'EU AI Act compliance deadline approaching',
                'deadline': '2026-08-01',
                'severity': 'high',
                'source_urls': ['https://eba.europa.eu/ai-act']
            }
        ],
        'action_items': [
            'Conduct AI risk assessment',
            'Implement transparency measures'
        ],
        'report': """# Financial Intelligence Report
Generated: 2024-12-03 10:00:00
Query: AI regulations in EU

## Executive Summary

This intelligence report analyzes 1 sources across EU, including 1 Tier-1 regulatory sources. The analysis identified 1 critical alerts requiring attention.

Among the critical alerts, 1 are classified as high severity, indicating immediate action may be required.

## Critical Alerts

### Alert 1: Compliance Deadline
**Severity:** HIGH
**Deadline:** 2026-08-01
**Description:** EU AI Act compliance deadline approaching
**Sources:** https://eba.europa.eu/ai-act

## Sources

1. [EU AI Act Implementation Guidelines](https://eba.europa.eu/ai-act) - Tier-1 Source - eba.europa.eu
""",
        'verified_report': '',
        'confidence_score': 0.85,
        'issues_found': [],
        'needs_human_review': False,
        'email_sent': False,
        'errors': [],
        'retry_count': 0
    }
    
    # Mock the send_email_report function to avoid actual email sending
    with patch('agents.email_delivery.send_email_report') as mock_send:
        # Configure mock to return success
        mock_send.return_value = {
            'success': True,
            'message': 'Email sent successfully to test@example.com',
            'status_code': 202
        }
        
        # Run the agent
        result_state = email_delivery_agent(state)
        
        # Verify email_sent was set to True (Requirement 9.6)
        assert result_state['email_sent'] == True, "email_sent should be True on success"
        
        # Verify send_email_report was called with correct parameters
        mock_send.assert_called_once()
        call_args = mock_send.call_args
        
        # Verify report was passed
        assert call_args[1]['report'] == state['report'], "Report should be passed to email sender"
        
        # Verify category was passed (Requirement 9.2)
        assert call_args[1]['category'] == 'ai_ml', "Category should be passed for subject line"
        
        # Verify confidence score was passed (Requirement 9.4)
        assert call_args[1]['confidence_score'] == 0.85, "Confidence score should be passed"
        
        # Verify critical alerts count was passed (Requirement 9.3)
        assert call_args[1]['critical_alerts_count'] == 1, "Critical alerts count should be passed"
        
        # Verify source counts were passed (Requirement 9.4)
        assert call_args[1]['total_sources'] == 1, "Total sources should be passed"
        assert call_args[1]['tier1_sources'] == 1, "Tier-1 sources should be passed"


def test_email_delivery_with_no_report():
    """
    Test email delivery when no report is available.
    
    Validates that the agent handles the case where no report exists
    and logs an appropriate error.
    
    Requirements: 9.5
    """
    state: FintechAgentState = {
        'query': 'test query',
        'structured_query': {},
        'category': 'regulatory',
        'jurisdictions': [],
        'search_queries': [],
        'raw_search_results': [],
        'prioritized_results': [],
        'extracted_intel': [],
        'critical_alerts': [],
        'action_items': [],
        'report': '',  # No report
        'verified_report': '',
        'confidence_score': 0.0,
        'issues_found': [],
        'needs_human_review': False,
        'email_sent': False,
        'errors': [],
        'retry_count': 0
    }
    
    # Run the agent
    result_state = email_delivery_agent(state)
    
    # Verify email_sent is False
    assert result_state['email_sent'] == False, "email_sent should be False when no report"
    
    # Verify error was logged
    assert len(result_state['errors']) > 0, "Error should be logged"
    assert 'No report available' in result_state['errors'][0]['error_message'], \
        "Error message should indicate no report"


def test_email_delivery_with_sendgrid_failure():
    """
    Test email delivery when SendGrid API fails.
    
    Validates that the agent properly handles SendGrid API failures
    and logs the error.
    
    Requirements: 9.5, 9.6
    """
    state: FintechAgentState = {
        'query': 'test query',
        'structured_query': {},
        'category': 'regulatory',
        'jurisdictions': [],
        'search_queries': [],
        'raw_search_results': [],
        'prioritized_results': [],
        'extracted_intel': [
            {
                'url': 'https://example.com/test',
                'title': 'Test Article',
                'source_domain': 'example.com',
                'credibility_score': 5,
                'regulatory_body': None,
                'jurisdiction': None,
                'effective_date': None,
                'compliance_deadline': None,
                'entities_affected': [],
                'key_requirements': [],
                'penalties': None,
                'operational_changes': [],
                'cost_implications': None,
                'related_regulations': []
            }
        ],
        'critical_alerts': [],
        'action_items': [],
        'report': '# Test Report\n\nThis is a test report.',
        'verified_report': '',
        'confidence_score': 0.5,
        'issues_found': [],
        'needs_human_review': False,
        'email_sent': False,
        'errors': [],
        'retry_count': 0
    }
    
    # Mock the send_email_report function to simulate failure
    with patch('agents.email_delivery.send_email_report') as mock_send:
        # Configure mock to return failure
        mock_send.return_value = {
            'success': False,
            'message': 'Email delivery failed',
            'error': 'SendGrid API error: Invalid API key'
        }
        
        # Run the agent
        result_state = email_delivery_agent(state)
        
        # Verify email_sent is False (Requirement 9.6)
        assert result_state['email_sent'] == False, "email_sent should be False on failure"
        
        # Verify error was logged (Requirement 9.5)
        assert len(result_state['errors']) > 0, "Error should be logged on failure"
        assert 'email_delivery' in result_state['errors'][0]['agent'], \
            "Error should be attributed to email_delivery agent"


def test_email_delivery_calculates_correct_counts():
    """
    Test that email delivery correctly calculates source counts.
    
    Validates that the agent properly counts total sources and Tier-1 sources
    for inclusion in the email footer.
    
    Requirements: 9.4
    """
    state: FintechAgentState = {
        'query': 'test query',
        'structured_query': {},
        'category': 'regulatory',
        'jurisdictions': [],
        'search_queries': [],
        'raw_search_results': [],
        'prioritized_results': [],
        'extracted_intel': [
            {
                'url': 'https://sec.gov/test1',
                'title': 'SEC Article',
                'source_domain': 'sec.gov',
                'credibility_score': 10,  # Tier-1
                'regulatory_body': 'SEC',
                'jurisdiction': 'US',
                'effective_date': None,
                'compliance_deadline': None,
                'entities_affected': [],
                'key_requirements': [],
                'penalties': None,
                'operational_changes': [],
                'cost_implications': None,
                'related_regulations': []
            },
            {
                'url': 'https://bloomberg.com/test2',
                'title': 'Bloomberg Article',
                'source_domain': 'bloomberg.com',
                'credibility_score': 7,  # Tier-2
                'regulatory_body': None,
                'jurisdiction': None,
                'effective_date': None,
                'compliance_deadline': None,
                'entities_affected': [],
                'key_requirements': [],
                'penalties': None,
                'operational_changes': [],
                'cost_implications': None,
                'related_regulations': []
            },
            {
                'url': 'https://fca.org.uk/test3',
                'title': 'FCA Article',
                'source_domain': 'fca.org.uk',
                'credibility_score': 10,  # Tier-1
                'regulatory_body': 'FCA',
                'jurisdiction': 'UK',
                'effective_date': None,
                'compliance_deadline': None,
                'entities_affected': [],
                'key_requirements': [],
                'penalties': None,
                'operational_changes': [],
                'cost_implications': None,
                'related_regulations': []
            }
        ],
        'critical_alerts': [],
        'action_items': [],
        'report': '# Test Report\n\nThis is a test report.',
        'verified_report': '',
        'confidence_score': 0.8,
        'issues_found': [],
        'needs_human_review': False,
        'email_sent': False,
        'errors': [],
        'retry_count': 0
    }
    
    # Mock the send_email_report function
    with patch('agents.email_delivery.send_email_report') as mock_send:
        mock_send.return_value = {
            'success': True,
            'message': 'Email sent successfully',
            'status_code': 202
        }
        
        # Run the agent
        result_state = email_delivery_agent(state)
        
        # Verify counts passed to email sender
        call_args = mock_send.call_args
        assert call_args[1]['total_sources'] == 3, "Should count all 3 sources"
        assert call_args[1]['tier1_sources'] == 2, "Should count 2 Tier-1 sources (score >= 10)"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
