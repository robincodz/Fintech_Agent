"""
Report Generation Agent

This agent synthesizes all extracted intelligence, critical alerts, and action items
into a comprehensive markdown-formatted intelligence report. The report includes an
executive summary, jurisdiction-based organization, critical alerts, action items,
detailed findings, and complete source citations.

Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7, 7.8
"""

import os
import time
from typing import List, Dict
from datetime import datetime
from dotenv import load_dotenv
import google.generativeai as genai

from config.prompts import REPORT_GENERATION_PROMPT
from config.fintech_config import MAX_RETRIES, BACKOFF_FACTOR
from workflow import FintechAgentState

# Load environment variables
load_dotenv()


def report_generation_agent(state: FintechAgentState) -> FintechAgentState:
    """
    Generate comprehensive intelligence report.
    
    This agent synthesizes all gathered intelligence into a structured markdown report
    with executive summary, jurisdiction-based organization, critical alerts, action items,
    detailed findings, and complete source citations.
    
    Args:
        state: Current workflow state containing extracted_intel, critical_alerts, action_items
        
    Returns:
        Updated state with report populated
        
    Requirements:
        - 7.1: Generate structured Intelligence Report from all inputs
        - 7.2: Include executive summary of 2-3 paragraphs
        - 7.3: Group regulatory updates by jurisdiction
        - 7.4: List critical alerts with deadlines and severity
        - 7.5: Present action items as numbered list
        - 7.6: List all sources with URL, title, and credibility tier
        - 7.7: Cite specific sources for all data and findings
        - 7.8: Output report in markdown format
    """
    extracted_intel = state.get('extracted_intel', [])
    critical_alerts = state.get('critical_alerts', [])
    action_items = state.get('action_items', [])
    structured_query = state.get('structured_query', {})
    category = state.get('category', 'regulatory')
    jurisdictions = state.get('jurisdictions', [])
    errors = state.get('errors', [])
    
    # Check if we have any intelligence to report on
    if not extracted_intel:
        # Generate minimal report indicating no results found
        state['report'] = _generate_no_results_report(
            structured_query.get('original_query', state.get('query', '')),
            category
        )
        return state
    
    # Initialize Gemini API client
    api_key = os.getenv('GOOGLE_API_KEY')
    if not api_key:
        errors.append({
            'timestamp': time.time(),
            'agent': 'report_generation',
            'error': 'GOOGLE_API_KEY not found in environment',
            'context': {}
        })
        state['errors'] = errors
        # Generate fallback report
        state['report'] = _generate_fallback_report(
            extracted_intel, critical_alerts, action_items, structured_query, category, jurisdictions
        )
        return state
    
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.0-flash-exp')
    
    # Format data for prompt
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    original_query = structured_query.get('original_query', state.get('query', ''))
    intel_formatted = _format_intelligence_for_prompt(extracted_intel)
    alerts_formatted = _format_alerts_for_prompt(critical_alerts)
    actions_formatted = _format_actions_for_prompt(action_items)
    jurisdictions_str = ', '.join(jurisdictions) if jurisdictions else 'Multiple'
    
    # Format the prompt (Requirements 7.1-7.8)
    prompt = REPORT_GENERATION_PROMPT.format(
        original_query=original_query,
        category=category,
        jurisdictions=jurisdictions_str,
        extracted_intel=intel_formatted,
        critical_alerts=alerts_formatted,
        action_items=actions_formatted,
        timestamp=timestamp
    )
    
    # Retry logic for API calls
    for attempt in range(MAX_RETRIES):
        try:
            # Call Gemini API to generate report
            response = model.generate_content(prompt)
            report_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if report_text.startswith('```markdown'):
                report_text = report_text[11:]
            elif report_text.startswith('```'):
                report_text = report_text[3:]
            if report_text.endswith('```'):
                report_text = report_text[:-3]
            
            report_text = report_text.strip()
            
            # Validate report has required sections
            if _validate_report_structure(report_text):
                state['report'] = report_text
                break
            else:
                # Report structure invalid, retry or use fallback
                if attempt < MAX_RETRIES - 1:
                    wait_time = BACKOFF_FACTOR ** attempt
                    time.sleep(wait_time)
                    state['retry_count'] = state.get('retry_count', 0) + 1
                else:
                    # Use fallback report generation
                    errors.append({
                        'timestamp': time.time(),
                        'agent': 'report_generation',
                        'error': 'Generated report failed validation',
                        'context': {'attempt': attempt + 1}
                    })
                    state['report'] = _generate_fallback_report(
                        extracted_intel, critical_alerts, action_items, structured_query, category, jurisdictions
                    )
            
        except Exception as e:
            error_msg = f"Report generation error: {str(e)}"
            if attempt < MAX_RETRIES - 1:
                # Retry with exponential backoff
                wait_time = BACKOFF_FACTOR ** attempt
                time.sleep(wait_time)
                state['retry_count'] = state.get('retry_count', 0) + 1
            else:
                # Final attempt failed, use fallback
                errors.append({
                    'timestamp': time.time(),
                    'agent': 'report_generation',
                    'error': error_msg,
                    'context': {'attempt': attempt + 1}
                })
                state['report'] = _generate_fallback_report(
                    extracted_intel, critical_alerts, action_items, structured_query, category, jurisdictions
                )
    
    state['errors'] = errors
    return state


def _format_intelligence_for_prompt(extracted_intel: List[Dict]) -> str:
    """
    Format extracted intelligence for inclusion in report generation prompt.
    
    Args:
        extracted_intel: List of extracted intelligence objects
        
    Returns:
        Formatted string with all intelligence data
    """
    formatted_parts = []
    
    for idx, intel in enumerate(extracted_intel, 1):
        part = f"\n--- Source {idx} ---\n"
        part += f"Title: {intel.get('title', 'N/A')}\n"
        part += f"URL: {intel.get('url', 'N/A')}\n"
        part += f"Source: {intel.get('source_domain', 'N/A')}\n"
        part += f"Credibility: Tier-{_get_tier_from_score(intel.get('credibility_score', 1))}\n"
        part += f"Regulatory Body: {intel.get('regulatory_body', 'N/A')}\n"
        part += f"Jurisdiction: {intel.get('jurisdiction', 'N/A')}\n"
        part += f"Effective Date: {intel.get('effective_date', 'N/A')}\n"
        part += f"Compliance Deadline: {intel.get('compliance_deadline', 'N/A')}\n"
        part += f"Entities Affected: {', '.join(intel.get('entities_affected', []))}\n"
        part += f"Key Requirements: {'; '.join(intel.get('key_requirements', []))}\n"
        part += f"Penalties: {intel.get('penalties', 'N/A')}\n"
        part += f"Operational Changes: {'; '.join(intel.get('operational_changes', []))}\n"
        part += f"Cost Implications: {intel.get('cost_implications', 'N/A')}\n"
        part += f"Related Regulations: {', '.join(intel.get('related_regulations', []))}\n"
        
        formatted_parts.append(part)
    
    return '\n'.join(formatted_parts)


def _format_alerts_for_prompt(critical_alerts: List[Dict]) -> str:
    """
    Format critical alerts for inclusion in report generation prompt.
    
    Args:
        critical_alerts: List of critical alert objects
        
    Returns:
        Formatted string with all alerts
    """
    if not critical_alerts:
        return "No critical alerts identified."
    
    formatted_parts = []
    
    for idx, alert in enumerate(critical_alerts, 1):
        part = f"\n{idx}. {alert.get('type', 'N/A').upper()}\n"
        part += f"   Description: {alert.get('description', 'N/A')}\n"
        part += f"   Deadline: {alert.get('deadline', 'N/A')}\n"
        part += f"   Severity: {alert.get('severity', 'N/A')}\n"
        part += f"   Sources: {', '.join(alert.get('source_urls', []))}\n"
        
        formatted_parts.append(part)
    
    return '\n'.join(formatted_parts)


def _format_actions_for_prompt(action_items: List[str]) -> str:
    """
    Format action items for inclusion in report generation prompt.
    
    Args:
        action_items: List of action item strings
        
    Returns:
        Formatted string with all action items
    """
    if not action_items:
        return "No specific action items identified."
    
    formatted_parts = []
    
    for idx, action in enumerate(action_items, 1):
        formatted_parts.append(f"{idx}. {action}")
    
    return '\n'.join(formatted_parts)


def _get_tier_from_score(score: int) -> int:
    """
    Convert credibility score to tier number.
    
    Args:
        score: Credibility score (10, 7, 5, or 1)
        
    Returns:
        Tier number (1, 2, 3, or 4)
    """
    if score >= 10:
        return 1
    elif score >= 7:
        return 2
    elif score >= 5:
        return 3
    else:
        return 4


def _validate_report_structure(report: str) -> bool:
    """
    Validate that the generated report contains required sections.
    
    Args:
        report: Generated report text
        
    Returns:
        True if report has required structure, False otherwise
        
    Requirements: 7.2, 7.3, 7.4, 7.5, 7.6, 7.8
    """
    required_sections = [
        '# Financial Intelligence Report',
        '## Executive Summary',
        '## Sources'
    ]
    
    # Check for required sections
    for section in required_sections:
        if section not in report:
            return False
    
    # Check that report is not too short (should have substantial content)
    if len(report) < 500:
        return False
    
    return True


def _generate_fallback_report(
    extracted_intel: List[Dict],
    critical_alerts: List[Dict],
    action_items: List[str],
    structured_query: Dict,
    category: str,
    jurisdictions: List[str]
) -> str:
    """
    Generate a basic report when Gemini API fails.
    
    Creates a structured markdown report using template-based generation
    to ensure all required sections are present.
    
    Args:
        extracted_intel: List of extracted intelligence objects
        critical_alerts: List of critical alert objects
        action_items: List of action item strings
        structured_query: Parsed query object
        category: Query category
        jurisdictions: List of jurisdictions
        
    Returns:
        Markdown-formatted report string
        
    Requirements: 7.1-7.8
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    original_query = structured_query.get('original_query', 'N/A')
    
    # Build report sections
    report_parts = []
    
    # Header (Requirement 7.1, 7.8)
    report_parts.append("# Financial Intelligence Report")
    report_parts.append(f"Generated: {timestamp}")
    report_parts.append(f"Query: {original_query}")
    report_parts.append(f"Category: {category}")
    report_parts.append("")
    
    # Executive Summary (Requirement 7.2)
    report_parts.append("## Executive Summary")
    report_parts.append("")
    summary = _generate_executive_summary(extracted_intel, critical_alerts, jurisdictions)
    report_parts.append(summary)
    report_parts.append("")
    
    # Critical Alerts (Requirement 7.4)
    report_parts.append("## Critical Alerts")
    report_parts.append("")
    if critical_alerts:
        for idx, alert in enumerate(critical_alerts, 1):
            report_parts.append(f"### Alert {idx}: {alert.get('type', 'N/A').replace('_', ' ').title()}")
            report_parts.append(f"**Severity:** {alert.get('severity', 'N/A').upper()}")
            if alert.get('deadline'):
                report_parts.append(f"**Deadline:** {alert.get('deadline')}")
            report_parts.append(f"**Description:** {alert.get('description', 'N/A')}")
            if alert.get('source_urls'):
                report_parts.append(f"**Sources:** {', '.join(alert.get('source_urls', []))}")
            report_parts.append("")
    else:
        report_parts.append("No critical alerts identified.")
        report_parts.append("")
    
    # Regulatory Updates by Jurisdiction (Requirement 7.3)
    report_parts.append("## Regulatory Updates by Jurisdiction")
    report_parts.append("")
    jurisdiction_updates = _group_by_jurisdiction(extracted_intel)
    if jurisdiction_updates:
        for jurisdiction, intel_list in jurisdiction_updates.items():
            report_parts.append(f"### {jurisdiction}")
            report_parts.append("")
            for intel in intel_list:
                report_parts.append(f"**{intel.get('title', 'N/A')}**")
                if intel.get('regulatory_body'):
                    report_parts.append(f"- Regulatory Body: {intel.get('regulatory_body')}")
                if intel.get('effective_date'):
                    report_parts.append(f"- Effective Date: {intel.get('effective_date')}")
                if intel.get('key_requirements'):
                    report_parts.append(f"- Key Requirements: {'; '.join(intel.get('key_requirements', []))}")
                report_parts.append(f"- [Source: {intel.get('url', 'N/A')}]")
                report_parts.append("")
    else:
        report_parts.append("No jurisdiction-specific updates found.")
        report_parts.append("")
    
    # Compliance Action Items (Requirement 7.5, 7.7)
    report_parts.append("## Compliance Action Items")
    report_parts.append("")
    if action_items:
        for idx, action in enumerate(action_items, 1):
            report_parts.append(f"{idx}. {action}")
    else:
        report_parts.append("No specific action items identified.")
    report_parts.append("")
    
    # Detailed Findings (Requirement 7.7)
    report_parts.append("## Detailed Findings")
    report_parts.append("")
    for idx, intel in enumerate(extracted_intel, 1):
        report_parts.append(f"### Finding {idx}: {intel.get('title', 'N/A')}")
        report_parts.append(f"**Source:** {intel.get('source_domain', 'N/A')} (Tier-{_get_tier_from_score(intel.get('credibility_score', 1))})")
        report_parts.append(f"**URL:** {intel.get('url', 'N/A')}")
        report_parts.append("")
        
        if intel.get('regulatory_body'):
            report_parts.append(f"**Regulatory Body:** {intel.get('regulatory_body')}")
        if intel.get('jurisdiction'):
            report_parts.append(f"**Jurisdiction:** {intel.get('jurisdiction')}")
        if intel.get('effective_date'):
            report_parts.append(f"**Effective Date:** {intel.get('effective_date')}")
        if intel.get('compliance_deadline'):
            report_parts.append(f"**Compliance Deadline:** {intel.get('compliance_deadline')}")
        
        if intel.get('entities_affected'):
            report_parts.append(f"**Entities Affected:** {', '.join(intel.get('entities_affected', []))}")
        
        if intel.get('key_requirements'):
            report_parts.append("**Key Requirements:**")
            for req in intel.get('key_requirements', []):
                report_parts.append(f"- {req}")
        
        if intel.get('penalties'):
            report_parts.append(f"**Penalties:** {intel.get('penalties')}")
        
        if intel.get('operational_changes'):
            report_parts.append("**Operational Changes:**")
            for change in intel.get('operational_changes', []):
                report_parts.append(f"- {change}")
        
        if intel.get('cost_implications'):
            report_parts.append(f"**Cost Implications:** {intel.get('cost_implications')}")
        
        if intel.get('related_regulations'):
            report_parts.append(f"**Related Regulations:** {', '.join(intel.get('related_regulations', []))}")
        
        report_parts.append("")
    
    # Sources (Requirement 7.6, 7.7)
    report_parts.append("## Sources")
    report_parts.append("")
    for idx, intel in enumerate(extracted_intel, 1):
        tier = _get_tier_from_score(intel.get('credibility_score', 1))
        report_parts.append(
            f"{idx}. [{intel.get('title', 'N/A')}]({intel.get('url', 'N/A')}) - "
            f"Tier-{tier} Source - {intel.get('source_domain', 'N/A')}"
        )
    report_parts.append("")
    
    # Confidence Assessment
    report_parts.append("## Confidence Assessment")
    report_parts.append("")
    tier_1_count = sum(1 for intel in extracted_intel if intel.get('credibility_score', 0) >= 10)
    report_parts.append(f"Total Sources: {len(extracted_intel)}")
    report_parts.append(f"Tier-1 Sources: {tier_1_count}")
    report_parts.append("")
    
    return '\n'.join(report_parts)


def _generate_executive_summary(
    extracted_intel: List[Dict],
    critical_alerts: List[Dict],
    jurisdictions: List[str]
) -> str:
    """
    Generate a basic executive summary from intelligence data.
    
    Args:
        extracted_intel: List of extracted intelligence objects
        critical_alerts: List of critical alert objects
        jurisdictions: List of jurisdictions
        
    Returns:
        Executive summary text (2-3 paragraphs)
        
    Requirements: 7.2
    """
    summary_parts = []
    
    # Paragraph 1: Overview
    source_count = len(extracted_intel)
    tier_1_count = sum(1 for intel in extracted_intel if intel.get('credibility_score', 0) >= 10)
    alert_count = len(critical_alerts)
    jurisdiction_str = ', '.join(jurisdictions) if jurisdictions else 'multiple jurisdictions'
    
    summary_parts.append(
        f"This intelligence report analyzes {source_count} sources across {jurisdiction_str}, "
        f"including {tier_1_count} Tier-1 regulatory sources. "
        f"The analysis identified {alert_count} critical alerts requiring attention."
    )
    
    # Paragraph 2: Key findings
    if critical_alerts:
        high_severity = sum(1 for alert in critical_alerts if alert.get('severity') == 'high')
        if high_severity > 0:
            summary_parts.append(
                f"Among the critical alerts, {high_severity} are classified as high severity, "
                f"indicating immediate action may be required. "
                f"Key regulatory changes and compliance deadlines have been identified that may "
                f"impact operational procedures and require strategic planning."
            )
        else:
            summary_parts.append(
                "The identified alerts primarily relate to regulatory updates and compliance requirements "
                "that should be monitored. While no immediate high-severity issues were detected, "
                "organizations should review the detailed findings to assess potential impacts."
            )
    else:
        summary_parts.append(
            "The analysis did not identify any immediate critical alerts. However, the sources "
            "contain important regulatory updates and industry developments that warrant review "
            "for potential long-term strategic implications."
        )
    
    # Paragraph 3: Recommendations
    summary_parts.append(
        "Organizations should review the detailed findings and action items to determine "
        "specific compliance requirements and operational changes. All findings are supported "
        "by citations to authoritative sources for further investigation."
    )
    
    return '\n\n'.join(summary_parts)


def _group_by_jurisdiction(extracted_intel: List[Dict]) -> Dict[str, List[Dict]]:
    """
    Group intelligence by jurisdiction.
    
    Args:
        extracted_intel: List of extracted intelligence objects
        
    Returns:
        Dictionary mapping jurisdiction names to lists of intelligence objects
        
    Requirements: 7.3
    """
    grouped = {}
    
    for intel in extracted_intel:
        jurisdiction = intel.get('jurisdiction', 'Other')
        if not jurisdiction or jurisdiction == 'N/A':
            jurisdiction = 'Other'
        
        if jurisdiction not in grouped:
            grouped[jurisdiction] = []
        
        grouped[jurisdiction].append(intel)
    
    return grouped


def _generate_no_results_report(query: str, category: str) -> str:
    """
    Generate a minimal report when no intelligence was extracted.
    
    Args:
        query: Original user query
        category: Query category
        
    Returns:
        Markdown-formatted minimal report
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    report = f"""# Financial Intelligence Report
Generated: {timestamp}
Query: {query}
Category: {category}

## Executive Summary

No relevant intelligence sources were found for this query. This may be due to:
- The query topic being too specific or recent
- Limited availability of public information on this topic
- Search parameters that did not match available sources

Please consider refining your query or expanding the search criteria.

## Recommendations

1. Try broadening the search terms
2. Expand the time range
3. Include alternative jurisdictions
4. Check for alternative terminology or regulatory body names

## Sources

No sources were retrieved for this query.
"""
    
    return report
