"""
Email Delivery Agent

This agent formats and sends the intelligence report via email using SendGrid.
It includes the executive summary, critical alerts count, action items, full report,
and metadata footer with confidence score and source counts.

Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6
"""

from typing import List, Dict
from workflow import FintechAgentState
from utils.email_sender import send_email_report
from utils import log_error


def email_delivery_agent(state: FintechAgentState) -> FintechAgentState:
    """
    Send intelligence report via email.
    
    This agent takes the generated report and sends it via email using SendGrid.
    It formats the report with executive summary, critical alerts, action items,
    and includes metadata in the footer.
    
    Args:
        state: Current workflow state containing report, confidence_score, critical_alerts, etc.
        
    Returns:
        Updated state with email_sent status
        
    Requirements:
        - 9.1: Format report for email delivery (HTML and plain text)
        - 9.2: Create subject line with category and current date
        - 9.3: Include executive summary, critical alerts count, action items, full report text
        - 9.4: Add footer with confidence score, source count, Tier-1 source count
        - 9.5: Send email via SendGrid API and handle delivery errors
        - 9.6: Set email_sent to true on success
    """
    # Get data from state
    report = state.get('report', '')
    category = state.get('category', 'regulatory')
    confidence_score = state.get('confidence_score', 0.0)
    critical_alerts = state.get('critical_alerts', [])
    extracted_intel = state.get('extracted_intel', [])
    errors = state.get('errors', [])
    
    # Calculate counts
    critical_alerts_count = len(critical_alerts)
    total_sources = len(extracted_intel)
    tier1_sources = sum(1 for intel in extracted_intel if intel.get('credibility_score', 0) >= 10)
    
    # Check if we have a report to send
    if not report:
        error_entry = log_error(
            ValueError('No report available to send'),
            context={},
            agent_name='email_delivery'
        )
        errors.append(error_entry)
        state['errors'] = errors
        state['email_sent'] = False
        return state
    
    # Send email using the email sender utility (Requirements 9.1-9.5)
    result = send_email_report(
        report=report,
        category=category,
        confidence_score=confidence_score,
        critical_alerts_count=critical_alerts_count,
        total_sources=total_sources,
        tier1_sources=tier1_sources
    )
    
    # Handle result (Requirement 9.5, 9.6)
    if result['success']:
        # Email sent successfully (Requirement 9.6)
        state['email_sent'] = True
    else:
        # Email delivery failed (Requirement 9.5)
        state['email_sent'] = False
        error_entry = log_error(
            Exception(result.get('error', result['message'])),
            context={'message': result['message']},
            agent_name='email_delivery'
        )
        errors.append(error_entry)
        state['errors'] = errors
    
    return state
