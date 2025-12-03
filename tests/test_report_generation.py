"""
Unit tests for Report Generation Agent

Tests the report generation agent's ability to create comprehensive markdown reports
from extracted intelligence, critical alerts, and action items.
"""

import pytest
from agents.report_generation import report_generation_agent
from workflow import FintechAgentState


def test_report_generation_with_full_data():
    """
    Test report generation with complete intelligence data.
    
    Validates that the agent generates a properly structured markdown report
    with all required sections when provided with complete data.
    
    Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7, 7.8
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
                'key_requirements': [
                    'Risk assessment for AI systems',
                    'Transparency requirements',
                    'Human oversight mechanisms'
                ],
                'penalties': 'Up to €35 million or 7% of global turnover',
                'operational_changes': [
                    'Implement AI governance framework',
                    'Establish AI risk management'
                ],
                'cost_implications': 'Significant compliance costs expected',
                'related_regulations': ['GDPR', 'MiCA']
            },
            {
                'url': 'https://reuters.com/eu-ai-act',
                'title': 'EU AI Act Enters Force',
                'source_domain': 'reuters.com',
                'credibility_score': 7,
                'regulatory_body': 'European Commission',
                'jurisdiction': 'EU',
                'effective_date': '2024-08-01',
                'compliance_deadline': None,
                'entities_affected': ['all AI providers'],
                'key_requirements': ['Compliance with AI Act provisions'],
                'penalties': None,
                'operational_changes': ['Update AI systems'],
                'cost_implications': None,
                'related_regulations': []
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
            'Implement transparency measures',
            'Establish human oversight'
        ],
        'report': '',
        'verified_report': '',
        'confidence_score': 0.0,
        'issues_found': [],
        'needs_human_review': False,
        'email_sent': False,
        'errors': [],
        'retry_count': 0
    }
    
    # Run the agent
    result_state = report_generation_agent(state)
    
    # Verify report was generated
    assert result_state['report'], "Report should be generated"
    assert len(result_state['report']) > 0, "Report should not be empty"
    
    # Verify required sections are present (Requirement 7.8)
    report = result_state['report']
    assert '# Financial Intelligence Report' in report, "Report should have main header"
    assert '## Executive Summary' in report, "Report should have executive summary (Req 7.2)"
    assert '## Sources' in report, "Report should have sources section (Req 7.6)"
    
    # Verify report contains data from intelligence
    assert 'EU' in report or 'European' in report, "Report should mention jurisdiction"
    assert 'AI' in report or 'ai' in report.lower(), "Report should mention AI topic"


def test_report_generation_with_no_intelligence():
    """
    Test report generation when no intelligence was extracted.
    
    Validates that the agent generates a minimal report indicating no results
    when no intelligence data is available.
    
    Requirements: 7.1, 7.8
    """
    state: FintechAgentState = {
        'query': 'obscure regulation query',
        'structured_query': {
            'original_query': 'obscure regulation query',
            'intent': 'gather intelligence',
            'topic': 'obscure regulation',
            'category': 'regulatory',
            'time_range': 'recent',
            'quantity': 5,
            'jurisdictions': [],
            'keywords': ['obscure', 'regulation']
        },
        'category': 'regulatory',
        'jurisdictions': [],
        'search_queries': [],
        'raw_search_results': [],
        'prioritized_results': [],
        'extracted_intel': [],  # No intelligence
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
    
    # Run the agent
    result_state = report_generation_agent(state)
    
    # Verify minimal report was generated
    assert result_state['report'], "Report should be generated even with no data"
    assert '# Financial Intelligence Report' in result_state['report'], "Report should have header"
    assert 'No relevant intelligence' in result_state['report'] or 'No sources' in result_state['report'], \
        "Report should indicate no results found"


def test_report_generation_with_multiple_jurisdictions():
    """
    Test report generation with intelligence from multiple jurisdictions.
    
    Validates that the agent properly groups findings by jurisdiction.
    
    Requirements: 7.3
    """
    state: FintechAgentState = {
        'query': 'crypto regulations',
        'structured_query': {
            'original_query': 'crypto regulations',
            'intent': 'gather intelligence',
            'topic': 'crypto regulations',
            'category': 'crypto_blockchain',
            'time_range': 'recent',
            'quantity': 5,
            'jurisdictions': ['US', 'EU'],
            'keywords': ['crypto', 'regulations']
        },
        'category': 'crypto_blockchain',
        'jurisdictions': ['US', 'EU'],
        'search_queries': [],
        'raw_search_results': [],
        'prioritized_results': [],
        'extracted_intel': [
            {
                'url': 'https://sec.gov/crypto',
                'title': 'SEC Crypto Guidance',
                'source_domain': 'sec.gov',
                'credibility_score': 10,
                'regulatory_body': 'SEC',
                'jurisdiction': 'US',
                'effective_date': '2024-01-01',
                'compliance_deadline': None,
                'entities_affected': ['crypto exchanges'],
                'key_requirements': ['Register as broker-dealer'],
                'penalties': None,
                'operational_changes': [],
                'cost_implications': None,
                'related_regulations': []
            },
            {
                'url': 'https://eba.europa.eu/mica',
                'title': 'MiCA Implementation',
                'source_domain': 'eba.europa.eu',
                'credibility_score': 10,
                'regulatory_body': 'EBA',
                'jurisdiction': 'EU',
                'effective_date': '2024-06-30',
                'compliance_deadline': None,
                'entities_affected': ['crypto asset service providers'],
                'key_requirements': ['Obtain authorization'],
                'penalties': None,
                'operational_changes': [],
                'cost_implications': None,
                'related_regulations': []
            }
        ],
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
    
    # Run the agent
    result_state = report_generation_agent(state)
    
    # Verify report contains both jurisdictions
    report = result_state['report']
    assert 'US' in report or 'United States' in report, "Report should mention US jurisdiction"
    assert 'EU' in report or 'European' in report, "Report should mention EU jurisdiction"


def test_report_generation_includes_critical_alerts():
    """
    Test that critical alerts are properly included in the report.
    
    Requirements: 7.4
    """
    state: FintechAgentState = {
        'query': 'compliance deadlines',
        'structured_query': {
            'original_query': 'compliance deadlines',
            'intent': 'gather intelligence',
            'topic': 'compliance',
            'category': 'regulatory',
            'time_range': 'recent',
            'quantity': 5,
            'jurisdictions': ['US'],
            'keywords': ['compliance', 'deadlines']
        },
        'category': 'regulatory',
        'jurisdictions': ['US'],
        'search_queries': [],
        'raw_search_results': [],
        'prioritized_results': [],
        'extracted_intel': [
            {
                'url': 'https://sec.gov/deadline',
                'title': 'New Compliance Deadline',
                'source_domain': 'sec.gov',
                'credibility_score': 10,
                'regulatory_body': 'SEC',
                'jurisdiction': 'US',
                'effective_date': '2024-12-31',
                'compliance_deadline': '2024-12-31',
                'entities_affected': ['all firms'],
                'key_requirements': ['Submit report'],
                'penalties': 'Fines up to $1M',
                'operational_changes': [],
                'cost_implications': None,
                'related_regulations': []
            }
        ],
        'critical_alerts': [
            {
                'type': 'compliance_deadline',
                'description': 'Year-end compliance deadline',
                'deadline': '2024-12-31',
                'severity': 'high',
                'source_urls': ['https://sec.gov/deadline']
            }
        ],
        'action_items': ['Submit compliance report by Dec 31'],
        'report': '',
        'verified_report': '',
        'confidence_score': 0.0,
        'issues_found': [],
        'needs_human_review': False,
        'email_sent': False,
        'errors': [],
        'retry_count': 0
    }
    
    # Run the agent
    result_state = report_generation_agent(state)
    
    # Verify critical alerts section exists
    report = result_state['report']
    assert '## Critical Alerts' in report or 'Critical Alert' in report, \
        "Report should have critical alerts section"
    assert '2024-12-31' in report, "Report should mention the deadline"
    assert 'high' in report.lower() or 'HIGH' in report, "Report should mention severity"


def test_report_generation_includes_action_items():
    """
    Test that action items are properly included in the report.
    
    Requirements: 7.5
    """
    state: FintechAgentState = {
        'query': 'action items',
        'structured_query': {
            'original_query': 'action items',
            'intent': 'gather intelligence',
            'topic': 'compliance',
            'category': 'regulatory',
            'time_range': 'recent',
            'quantity': 5,
            'jurisdictions': [],
            'keywords': ['action', 'items']
        },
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
        'action_items': [
            'Review new regulations',
            'Update compliance procedures',
            'Train staff on changes'
        ],
        'report': '',
        'verified_report': '',
        'confidence_score': 0.0,
        'issues_found': [],
        'needs_human_review': False,
        'email_sent': False,
        'errors': [],
        'retry_count': 0
    }
    
    # Run the agent
    result_state = report_generation_agent(state)
    
    # Verify action items section exists
    report = result_state['report']
    assert '## Compliance Action Items' in report or 'Action Items' in report, \
        "Report should have action items section"
    assert 'Review new regulations' in report, "Report should include first action item"
    assert 'Update compliance procedures' in report, "Report should include second action item"


def test_report_generation_includes_sources():
    """
    Test that all sources are properly listed with citations.
    
    Requirements: 7.6, 7.7
    """
    state: FintechAgentState = {
        'query': 'test query',
        'structured_query': {
            'original_query': 'test query',
            'intent': 'gather intelligence',
            'topic': 'test',
            'category': 'regulatory',
            'time_range': 'recent',
            'quantity': 5,
            'jurisdictions': [],
            'keywords': ['test']
        },
        'category': 'regulatory',
        'jurisdictions': [],
        'search_queries': [],
        'raw_search_results': [],
        'prioritized_results': [],
        'extracted_intel': [
            {
                'url': 'https://sec.gov/article1',
                'title': 'SEC Article 1',
                'source_domain': 'sec.gov',
                'credibility_score': 10,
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
                'url': 'https://bloomberg.com/article2',
                'title': 'Bloomberg Article 2',
                'source_domain': 'bloomberg.com',
                'credibility_score': 7,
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
        'report': '',
        'verified_report': '',
        'confidence_score': 0.0,
        'issues_found': [],
        'needs_human_review': False,
        'email_sent': False,
        'errors': [],
        'retry_count': 0
    }
    
    # Run the agent
    result_state = report_generation_agent(state)
    
    # Verify sources section exists and contains all sources
    report = result_state['report']
    assert '## Sources' in report, "Report should have sources section"
    assert 'sec.gov' in report, "Report should list SEC source"
    assert 'bloomberg.com' in report, "Report should list Bloomberg source"
    assert 'Tier-1' in report, "Report should indicate tier for SEC"
    assert 'Tier-2' in report, "Report should indicate tier for Bloomberg"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
