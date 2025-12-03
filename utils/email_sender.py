"""
Email Sender Utility

This module provides a wrapper for the SendGrid API to send email reports.
Handles email formatting, delivery, and error logging.

Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6
"""

import os
from typing import Optional, Dict
from datetime import datetime
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Content
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def send_email_report(
    report: str,
    category: str,
    confidence_score: float,
    critical_alerts_count: int,
    total_sources: int,
    tier1_sources: int,
    recipient_email: Optional[str] = None
) -> Dict[str, any]:
    """
    Send intelligence report via SendGrid API.
    
    Formats the report for email delivery with both HTML and plain text versions,
    creates an appropriate subject line, and includes metadata in the footer.
    
    Args:
        report: Markdown-formatted intelligence report
        category: Query category (regulatory, crypto_blockchain, etc.)
        confidence_score: Report confidence score (0.0-1.0)
        critical_alerts_count: Number of critical alerts identified
        total_sources: Total number of sources analyzed
        tier1_sources: Number of Tier-1 sources
        recipient_email: Optional recipient email (defaults to env variable)
        
    Returns:
        Dictionary with 'success' (bool), 'message' (str), and optional 'error' (str)
        
    Requirements:
        - 9.1: Format report for email delivery (HTML and plain text)
        - 9.2: Create subject line with category and current date
        - 9.3: Include executive summary, critical alerts count, action items, full report
        - 9.4: Add footer with confidence score, source count, Tier-1 source count
        - 9.5: Send via SendGrid API and handle delivery errors
        - 9.6: Log outcome and return delivery status
    """
    # Get configuration from environment
    api_key = os.getenv('SENDGRID_API_KEY')
    from_email = os.getenv('SENDGRID_FROM_EMAIL')
    from_name = os.getenv('SENDGRID_FROM_NAME', 'Fintech Intelligence Agent')
    to_email = recipient_email or os.getenv('RECIPIENT_EMAIL')
    
    # Validate configuration
    if not api_key:
        return {
            'success': False,
            'message': 'SendGrid API key not configured',
            'error': 'SENDGRID_API_KEY not found in environment'
        }
    
    if not from_email:
        return {
            'success': False,
            'message': 'Sender email not configured',
            'error': 'SENDGRID_FROM_EMAIL not found in environment'
        }
    
    if not to_email:
        return {
            'success': False,
            'message': 'Recipient email not configured',
            'error': 'RECIPIENT_EMAIL not found in environment'
        }
    
    try:
        # Create subject line (Requirement 9.2)
        current_date = datetime.now().strftime("%Y-%m-%d")
        category_display = category.replace('_', ' ').title()
        subject = f"Financial Intelligence Alert - {category_display} - {current_date}"
        
        # Extract executive summary from report
        executive_summary = _extract_executive_summary(report)
        
        # Format plain text email body (Requirement 9.3, 9.4)
        plain_text_body = _format_plain_text_email(
            report,
            executive_summary,
            critical_alerts_count,
            confidence_score,
            total_sources,
            tier1_sources
        )
        
        # Format HTML email body (Requirement 9.3, 9.4)
        html_body = _format_html_email(
            report,
            executive_summary,
            critical_alerts_count,
            confidence_score,
            total_sources,
            tier1_sources
        )
        
        # Create SendGrid message
        message = Mail(
            from_email=(from_email, from_name),
            to_emails=to_email,
            subject=subject,
            plain_text_content=Content("text/plain", plain_text_body),
            html_content=Content("text/html", html_body)
        )
        
        # Send email via SendGrid API (Requirement 9.5)
        sg = SendGridAPIClient(api_key)
        response = sg.send(message)
        
        # Check response status
        if response.status_code in [200, 201, 202]:
            return {
                'success': True,
                'message': f'Email sent successfully to {to_email}',
                'status_code': response.status_code
            }
        else:
            return {
                'success': False,
                'message': f'Email delivery failed with status {response.status_code}',
                'error': f'SendGrid returned status code {response.status_code}',
                'status_code': response.status_code
            }
            
    except Exception as e:
        # Handle delivery errors (Requirement 9.5, 9.6)
        error_msg = str(e)
        return {
            'success': False,
            'message': 'Email delivery failed due to exception',
            'error': error_msg
        }


def _extract_executive_summary(report: str) -> str:
    """
    Extract the executive summary section from the report.
    
    Args:
        report: Full markdown report
        
    Returns:
        Executive summary text or empty string if not found
    """
    lines = report.split('\n')
    summary_lines = []
    in_summary = False
    
    for line in lines:
        if '## Executive Summary' in line:
            in_summary = True
            continue
        elif in_summary and line.startswith('##'):
            # Reached next section
            break
        elif in_summary and line.strip():
            summary_lines.append(line)
    
    return '\n'.join(summary_lines).strip()


def _format_plain_text_email(
    report: str,
    executive_summary: str,
    critical_alerts_count: int,
    confidence_score: float,
    total_sources: int,
    tier1_sources: int
) -> str:
    """
    Format email body as plain text.
    
    Requirements: 9.3, 9.4
    
    Args:
        report: Full markdown report
        executive_summary: Extracted executive summary
        critical_alerts_count: Number of critical alerts
        confidence_score: Report confidence score
        total_sources: Total number of sources
        tier1_sources: Number of Tier-1 sources
        
    Returns:
        Plain text email body
    """
    parts = []
    
    # Header
    parts.append("=" * 70)
    parts.append("FINANCIAL INTELLIGENCE REPORT")
    parts.append("=" * 70)
    parts.append("")
    
    # Executive Summary (Requirement 9.3)
    if executive_summary:
        parts.append("EXECUTIVE SUMMARY")
        parts.append("-" * 70)
        parts.append(executive_summary)
        parts.append("")
    
    # Critical Alerts Count (Requirement 9.3)
    parts.append(f"🚨 CRITICAL ALERTS: {critical_alerts_count}")
    parts.append("")
    
    # Full Report (Requirement 9.3)
    parts.append("FULL REPORT")
    parts.append("-" * 70)
    parts.append(report)
    parts.append("")
    
    # Footer with metadata (Requirement 9.4)
    parts.append("=" * 70)
    parts.append("REPORT METADATA")
    parts.append("=" * 70)
    parts.append(f"Confidence Score: {confidence_score:.2f}")
    parts.append(f"Sources Analyzed: {total_sources}")
    parts.append(f"Tier-1 Sources: {tier1_sources}")
    parts.append("")
    parts.append("This is an automated intelligence report generated by the Fintech Intelligence Agent.")
    parts.append("=" * 70)
    
    return '\n'.join(parts)


def _format_html_email(
    report: str,
    executive_summary: str,
    critical_alerts_count: int,
    confidence_score: float,
    total_sources: int,
    tier1_sources: int
) -> str:
    """
    Format email body as HTML.
    
    Requirements: 9.3, 9.4
    
    Args:
        report: Full markdown report
        executive_summary: Extracted executive summary
        critical_alerts_count: Number of critical alerts
        confidence_score: Report confidence score
        total_sources: Total number of sources
        tier1_sources: Number of Tier-1 sources
        
    Returns:
        HTML email body
    """
    # Convert markdown to basic HTML (simple conversion)
    html_report = _markdown_to_html(report)
    
    # Determine confidence color
    if confidence_score >= 0.8:
        confidence_color = "#28a745"  # Green
    elif confidence_score >= 0.6:
        confidence_color = "#ffc107"  # Yellow
    else:
        confidence_color = "#dc3545"  # Red
    
    # Build HTML email
    html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f4f4f4;
        }}
        .container {{
            background-color: #ffffff;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .header {{
            background-color: #1a73e8;
            color: white;
            padding: 20px;
            border-radius: 8px 8px 0 0;
            margin: -30px -30px 30px -30px;
        }}
        .header h1 {{
            margin: 0;
            font-size: 24px;
        }}
        .alert-badge {{
            background-color: #dc3545;
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            display: inline-block;
            font-weight: bold;
            margin: 20px 0;
        }}
        .executive-summary {{
            background-color: #f8f9fa;
            padding: 20px;
            border-left: 4px solid #1a73e8;
            margin: 20px 0;
        }}
        .report-content {{
            margin: 30px 0;
        }}
        .footer {{
            background-color: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            margin-top: 30px;
            border-top: 3px solid #1a73e8;
        }}
        .metadata {{
            display: flex;
            justify-content: space-around;
            margin: 20px 0;
        }}
        .metadata-item {{
            text-align: center;
        }}
        .metadata-value {{
            font-size: 24px;
            font-weight: bold;
            color: #1a73e8;
        }}
        .metadata-label {{
            font-size: 12px;
            color: #666;
            text-transform: uppercase;
        }}
        .confidence-score {{
            color: {confidence_color};
        }}
        h2 {{
            color: #1a73e8;
            border-bottom: 2px solid #e0e0e0;
            padding-bottom: 10px;
        }}
        h3 {{
            color: #333;
        }}
        a {{
            color: #1a73e8;
            text-decoration: none;
        }}
        a:hover {{
            text-decoration: underline;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 Financial Intelligence Report</h1>
        </div>
        
        <div class="alert-badge">
            🚨 {critical_alerts_count} Critical Alert{"s" if critical_alerts_count != 1 else ""}
        </div>
        
        <div class="executive-summary">
            <h2 style="margin-top: 0; border: none;">Executive Summary</h2>
            <p>{executive_summary.replace(chr(10), '<br>')}</p>
        </div>
        
        <div class="report-content">
            {html_report}
        </div>
        
        <div class="footer">
            <h3 style="text-align: center; margin-top: 0;">Report Metadata</h3>
            <div class="metadata">
                <div class="metadata-item">
                    <div class="metadata-value confidence-score">{confidence_score:.2f}</div>
                    <div class="metadata-label">Confidence Score</div>
                </div>
                <div class="metadata-item">
                    <div class="metadata-value">{total_sources}</div>
                    <div class="metadata-label">Sources Analyzed</div>
                </div>
                <div class="metadata-item">
                    <div class="metadata-value">{tier1_sources}</div>
                    <div class="metadata-label">Tier-1 Sources</div>
                </div>
            </div>
            <p style="text-align: center; color: #666; font-size: 12px; margin-top: 20px;">
                This is an automated intelligence report generated by the Fintech Intelligence Agent.
            </p>
        </div>
    </div>
</body>
</html>
"""
    
    return html


def _markdown_to_html(markdown_text: str) -> str:
    """
    Convert markdown to basic HTML.
    
    This is a simple converter that handles common markdown elements.
    For production use, consider using a library like markdown2 or mistune.
    
    Args:
        markdown_text: Markdown-formatted text
        
    Returns:
        HTML-formatted text
    """
    lines = markdown_text.split('\n')
    html_lines = []
    in_list = False
    
    for line in lines:
        # Skip the main title (already in header)
        if line.startswith('# Financial Intelligence Report'):
            continue
        
        # Headers
        if line.startswith('### '):
            html_lines.append(f'<h3>{line[4:]}</h3>')
        elif line.startswith('## '):
            html_lines.append(f'<h2>{line[3:]}</h2>')
        elif line.startswith('# '):
            html_lines.append(f'<h1>{line[2:]}</h1>')
        # Lists
        elif line.strip().startswith('- '):
            if not in_list:
                html_lines.append('<ul>')
                in_list = True
            html_lines.append(f'<li>{line.strip()[2:]}</li>')
        elif line.strip() and line[0].isdigit() and '. ' in line:
            # Numbered list
            content = line.split('. ', 1)[1] if '. ' in line else line
            html_lines.append(f'<li>{content}</li>')
        # Bold text
        elif '**' in line:
            line = line.replace('**', '<strong>', 1).replace('**', '</strong>', 1)
            html_lines.append(f'<p>{line}</p>')
        # Links [text](url)
        elif '[' in line and '](' in line:
            import re
            line = re.sub(r'\[([^\]]+)\]\(([^\)]+)\)', r'<a href="\2">\1</a>', line)
            html_lines.append(f'<p>{line}</p>')
        # Regular paragraph
        elif line.strip():
            if in_list:
                html_lines.append('</ul>')
                in_list = False
            html_lines.append(f'<p>{line}</p>')
        else:
            if in_list:
                html_lines.append('</ul>')
                in_list = False
            html_lines.append('<br>')
    
    if in_list:
        html_lines.append('</ul>')
    
    return '\n'.join(html_lines)
