"""
Unit tests for Email Sender Utility

Tests the email sender utility's formatting and SendGrid integration.
"""

import pytest
from unittest.mock import patch, MagicMock
from utils.email_sender import (
    send_email_report,
    _extract_executive_summary,
    _format_plain_text_email,
    _format_html_email,
    _markdown_to_html
)


def test_extract_executive_summary():
    """Test extraction of executive summary from report."""
    report = """# Financial Intelligence Report
Generated: 2024-12-03

## Executive Summary

This is the first paragraph of the summary.

This is the second paragraph of the summary.

## Critical Alerts

Some alerts here.
"""
    
    summary = _extract_executive_summary(report)
    assert 'first paragraph' in summary
    assert 'second paragraph' in summary
    assert 'Critical Alerts' not in summary


def test_format_plain_text_email():
    """Test plain text email formatting."""
    report = "# Test Report\n\nThis is a test."
    summary = "This is the executive summary."
    
    plain_text = _format_plain_text_email(
        report=report,
        executive_summary=summary,
        critical_alerts_count=2,
        confidence_score=0.85,
        total_sources=5,
        tier1_sources=3
    )
    
    assert 'EXECUTIVE SUMMARY' in plain_text
    assert 'This is the executive summary' in plain_text
    assert '🚨 CRITICAL ALERTS: 2' in plain_text
    assert 'Confidence Score: 0.85' in plain_text
    assert 'Sources Analyzed: 5' in plain_text
    assert 'Tier-1 Sources: 3' in plain_text


def test_format_html_email():
    """Test HTML email formatting."""
    report = "# Test Report\n\n## Section 1\n\nContent here."
    summary = "Executive summary text."
    
    html = _format_html_email(
        report=report,
        executive_summary=summary,
        critical_alerts_count=1,
        confidence_score=0.75,
        total_sources=3,
        tier1_sources=2
    )
    
    assert '<!DOCTYPE html>' in html
    assert 'Executive summary text' in html
    assert '1 Critical Alert' in html
    assert '0.75' in html
    assert 'confidence-score' in html


def test_markdown_to_html_headers():
    """Test markdown to HTML conversion for headers."""
    markdown = "## Test Header\n\n### Subheader"
    html = _markdown_to_html(markdown)
    
    assert '<h2>Test Header</h2>' in html
    assert '<h3>Subheader</h3>' in html


def test_markdown_to_html_lists():
    """Test markdown to HTML conversion for lists."""
    markdown = "- Item 1\n- Item 2\n- Item 3"
    html = _markdown_to_html(markdown)
    
    assert '<ul>' in html
    assert '<li>Item 1</li>' in html
    assert '<li>Item 2</li>' in html
    assert '</ul>' in html


def test_markdown_to_html_links():
    """Test markdown to HTML conversion for links."""
    markdown = "[Google](https://google.com)"
    html = _markdown_to_html(markdown)
    
    assert '<a href="https://google.com">Google</a>' in html


def test_send_email_report_missing_api_key():
    """Test send_email_report when API key is missing."""
    with patch('utils.email_sender.os.getenv') as mock_getenv:
        # Simulate missing API key
        def getenv_side_effect(key, default=None):
            if key == 'SENDGRID_API_KEY':
                return None
            elif key == 'SENDGRID_FROM_EMAIL':
                return 'test@example.com'
            elif key == 'RECIPIENT_EMAIL':
                return 'recipient@example.com'
            return default
        
        mock_getenv.side_effect = getenv_side_effect
        
        result = send_email_report(
            report="Test report",
            category="regulatory",
            confidence_score=0.8,
            critical_alerts_count=1,
            total_sources=5,
            tier1_sources=2
        )
        
        assert result['success'] == False
        assert 'API key not configured' in result['message']


def test_send_email_report_missing_recipient():
    """Test send_email_report when recipient email is missing."""
    with patch('utils.email_sender.os.getenv') as mock_getenv:
        # Simulate missing recipient
        def getenv_side_effect(key, default=None):
            if key == 'SENDGRID_API_KEY':
                return 'test_api_key'
            elif key == 'SENDGRID_FROM_EMAIL':
                return 'test@example.com'
            elif key == 'RECIPIENT_EMAIL':
                return None
            return default
        
        mock_getenv.side_effect = getenv_side_effect
        
        result = send_email_report(
            report="Test report",
            category="regulatory",
            confidence_score=0.8,
            critical_alerts_count=1,
            total_sources=5,
            tier1_sources=2
        )
        
        assert result['success'] == False
        assert 'Recipient email not configured' in result['message']


def test_send_email_report_success():
    """Test successful email sending."""
    with patch('utils.email_sender.os.getenv') as mock_getenv, \
         patch('utils.email_sender.SendGridAPIClient') as mock_sg_client:
        
        # Mock environment variables
        def getenv_side_effect(key, default=None):
            env_vars = {
                'SENDGRID_API_KEY': 'test_api_key',
                'SENDGRID_FROM_EMAIL': 'sender@example.com',
                'SENDGRID_FROM_NAME': 'Test Sender',
                'RECIPIENT_EMAIL': 'recipient@example.com'
            }
            return env_vars.get(key, default)
        
        mock_getenv.side_effect = getenv_side_effect
        
        # Mock SendGrid client
        mock_response = MagicMock()
        mock_response.status_code = 202
        mock_sg_instance = MagicMock()
        mock_sg_instance.send.return_value = mock_response
        mock_sg_client.return_value = mock_sg_instance
        
        result = send_email_report(
            report="# Test Report\n\n## Executive Summary\n\nTest summary.",
            category="ai_ml",
            confidence_score=0.85,
            critical_alerts_count=2,
            total_sources=5,
            tier1_sources=3
        )
        
        assert result['success'] == True
        assert 'Email sent successfully' in result['message']
        assert result['status_code'] == 202
        
        # Verify SendGrid client was called
        mock_sg_instance.send.assert_called_once()


def test_send_email_report_sendgrid_error():
    """Test email sending when SendGrid returns an error."""
    with patch('utils.email_sender.os.getenv') as mock_getenv, \
         patch('utils.email_sender.SendGridAPIClient') as mock_sg_client:
        
        # Mock environment variables
        def getenv_side_effect(key, default=None):
            env_vars = {
                'SENDGRID_API_KEY': 'test_api_key',
                'SENDGRID_FROM_EMAIL': 'sender@example.com',
                'RECIPIENT_EMAIL': 'recipient@example.com'
            }
            return env_vars.get(key, default)
        
        mock_getenv.side_effect = getenv_side_effect
        
        # Mock SendGrid client to raise exception
        mock_sg_instance = MagicMock()
        mock_sg_instance.send.side_effect = Exception("SendGrid API error")
        mock_sg_client.return_value = mock_sg_instance
        
        result = send_email_report(
            report="Test report",
            category="regulatory",
            confidence_score=0.8,
            critical_alerts_count=1,
            total_sources=5,
            tier1_sources=2
        )
        
        assert result['success'] == False
        assert 'Email delivery failed' in result['message']
        assert 'SendGrid API error' in result['error']


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
