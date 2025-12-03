"""
Intelligence Analysis Agent

This agent analyzes extracted intelligence to identify critical alerts and action items.
It identifies time-sensitive information (deadlines, enforcement actions), creates
critical alerts with severity levels, extracts compliance action items, and
cross-references information from multiple sources.

Requirements: 6.1, 6.2, 6.3, 6.4, 6.5
"""

import os
import json
from typing import List, Dict, Optional
from datetime import datetime
from workflow import FintechAgentState
from config.prompts import INTELLIGENCE_ANALYSIS_PROMPT
from config.fintech_config import MAX_RETRIES, BACKOFF_FACTOR
from utils import log_error, retry_with_backoff, increment_retry_count
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()


def intelligence_analysis_agent(state: FintechAgentState) -> FintechAgentState:
    """
    Analyze intelligence and identify critical items.
    
    This agent processes extracted intelligence from all sources to identify
    time-sensitive information, create critical alerts with severity levels,
    extract compliance action items, and cross-reference information across
    multiple sources to consolidate findings.
    
    Args:
        state: Current workflow state containing extracted_intel
        
    Returns:
        Updated state with critical_alerts and action_items populated
        
    Requirements:
        - 6.1: Identify time-sensitive information (deadlines, enforcement actions)
        - 6.2: Create critical alerts with type, description, deadline, severity, source_urls
        - 6.3: Extract compliance action items
        - 6.4: Cross-reference and consolidate information from multiple sources
        - 6.5: Output critical alerts and action items as structured data
    """
    extracted_intel = state.get('extracted_intel', [])
    structured_query = state.get('structured_query', {})
    errors = state.get('errors', [])
    
    if not extracted_intel:
        # No intelligence to analyze
        state['critical_alerts'] = []
        state['action_items'] = []
        return state
    
    # Initialize Gemini API
    api_key = os.getenv('GOOGLE_API_KEY')
    if not api_key:
        error_entry = log_error(
            ValueError('GOOGLE_API_KEY environment variable not set'),
            context={},
            agent_name='intelligence_analysis'
        )
        errors.append(error_entry)
        state['errors'] = errors
        state['critical_alerts'] = []
        state['action_items'] = []
        return state
    
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.5-flash')
    
    try:
        # Format extracted intelligence for analysis
        intel_summary = _format_intelligence_for_analysis(extracted_intel)
        original_query = structured_query.get('original_query', state.get('query', ''))
        
        # Format prompt with intelligence data
        prompt = INTELLIGENCE_ANALYSIS_PROMPT.format(
            extracted_intel=intel_summary,
            original_query=original_query
        )
        
        # Call Gemini API with retry logic (Requirements 6.1, 6.2, 6.3, 6.4)
        analysis_result = _analyze_with_gemini(model, prompt, state)
        
        if analysis_result:
            # Extract critical alerts and action items (Requirement 6.5)
            critical_alerts = analysis_result.get('critical_alerts', [])
            action_items = analysis_result.get('action_items', [])
            
            # Validate and enrich critical alerts
            validated_alerts = _validate_critical_alerts(critical_alerts)
            
            # Update state with analysis results
            state['critical_alerts'] = validated_alerts
            state['action_items'] = action_items
        else:
            # Analysis failed, use fallback logic
            error_entry = log_error(
                ValueError('Intelligence analysis with Gemini failed'),
                context={'error': 'Using fallback logic'},
                agent_name='intelligence_analysis'
            )
            errors.append(error_entry)
            
            # Fallback: Extract basic alerts from intelligence data
            fallback_alerts, fallback_actions = _fallback_analysis(extracted_intel)
            state['critical_alerts'] = fallback_alerts
            state['action_items'] = fallback_actions
        
    except Exception as e:
        # Handle analysis errors gracefully
        error_entry = log_error(
            e,
            context={'error': 'Intelligence analysis error'},
            agent_name='intelligence_analysis'
        )
        errors.append(error_entry)
        
        # Use fallback analysis
        fallback_alerts, fallback_actions = _fallback_analysis(extracted_intel)
        state['critical_alerts'] = fallback_alerts
        state['action_items'] = fallback_actions
    
    state['errors'] = errors
    return state


def _format_intelligence_for_analysis(extracted_intel: List[Dict]) -> str:
    """
    Format extracted intelligence into a readable summary for analysis.
    
    Args:
        extracted_intel: List of extracted intelligence objects
        
    Returns:
        Formatted string summarizing all intelligence
    """
    summary_parts = []
    
    for idx, intel in enumerate(extracted_intel, 1):
        summary = f"\n--- Source {idx} ---\n"
        summary += f"URL: {intel.get('url', 'N/A')}\n"
        summary += f"Title: {intel.get('title', 'N/A')}\n"
        summary += f"Source: {intel.get('source_domain', 'N/A')} (Credibility: {intel.get('credibility_score', 1)})\n"
        summary += f"Regulatory Body: {intel.get('regulatory_body', 'N/A')}\n"
        summary += f"Jurisdiction: {intel.get('jurisdiction', 'N/A')}\n"
        summary += f"Effective Date: {intel.get('effective_date', 'N/A')}\n"
        summary += f"Compliance Deadline: {intel.get('compliance_deadline', 'N/A')}\n"
        summary += f"Entities Affected: {', '.join(intel.get('entities_affected', []))}\n"
        summary += f"Key Requirements: {', '.join(intel.get('key_requirements', []))}\n"
        summary += f"Penalties: {intel.get('penalties', 'N/A')}\n"
        summary += f"Operational Changes: {', '.join(intel.get('operational_changes', []))}\n"
        summary += f"Cost Implications: {intel.get('cost_implications', 'N/A')}\n"
        summary += f"Related Regulations: {', '.join(intel.get('related_regulations', []))}\n"
        
        summary_parts.append(summary)
    
    return '\n'.join(summary_parts)


def _analyze_with_gemini(model, prompt: str, state: Dict) -> Optional[Dict]:
    """
    Analyze intelligence using Gemini API with retry logic.
    
    Args:
        model: Gemini model instance
        prompt: Formatted analysis prompt
        state: Current workflow state for retry tracking
        
    Returns:
        Dictionary with critical_alerts and action_items or None if analysis fails
    """
    # Define the API call function for retry logic
    def call_gemini_api():
        response = model.generate_content(prompt)
        response_text = response.text.strip()
        
        # Parse JSON response
        # Remove markdown code blocks if present
        if response_text.startswith('```json'):
            response_text = response_text[7:]
        if response_text.startswith('```'):
            response_text = response_text[3:]
        if response_text.endswith('```'):
            response_text = response_text[:-3]
        
        response_text = response_text.strip()
        
        # Parse JSON
        analysis = json.loads(response_text)
        
        # Validate structure
        if 'critical_alerts' not in analysis or 'action_items' not in analysis:
            raise ValueError("Invalid analysis structure")
        
        return analysis
    
    # Callback to increment retry count
    def on_retry_callback(attempt: int, error: Exception):
        increment_retry_count(state)
    
    try:
        # Use retry_with_backoff for API calls
        retry_func = retry_with_backoff(
            call_gemini_api,
            max_retries=MAX_RETRIES,
            backoff_factor=BACKOFF_FACTOR,
            exceptions=(json.JSONDecodeError, ValueError, Exception),
            on_retry=on_retry_callback
        )
        
        return retry_func()
        
    except Exception:
        return None


def _validate_critical_alerts(alerts: List[Dict]) -> List[Dict]:
    """
    Validate and enrich critical alert objects.
    
    Ensures all required fields are present and properly formatted.
    
    Args:
        alerts: List of critical alert dictionaries
        
    Returns:
        List of validated and enriched alert dictionaries
        
    Requirements: 6.2
    """
    validated = []
    
    for alert in alerts:
        # Ensure all required fields exist
        validated_alert = {
            'type': alert.get('type', 'breaking_change'),
            'description': alert.get('description', ''),
            'deadline': alert.get('deadline'),  # Can be None
            'severity': alert.get('severity', 'medium'),
            'source_urls': alert.get('source_urls', [])
        }
        
        # Validate type
        valid_types = ['compliance_deadline', 'enforcement_action', 'breaking_change']
        if validated_alert['type'] not in valid_types:
            validated_alert['type'] = 'breaking_change'
        
        # Validate severity
        valid_severities = ['high', 'medium', 'low']
        if validated_alert['severity'] not in valid_severities:
            validated_alert['severity'] = 'medium'
        
        # Ensure source_urls is a list
        if not isinstance(validated_alert['source_urls'], list):
            validated_alert['source_urls'] = []
        
        # Only add alerts with descriptions
        if validated_alert['description']:
            validated.append(validated_alert)
    
    return validated


def _fallback_analysis(extracted_intel: List[Dict]) -> tuple[List[Dict], List[str]]:
    """
    Fallback analysis when Gemini API fails.
    
    Performs basic rule-based extraction of critical alerts and action items
    from the intelligence data.
    
    Args:
        extracted_intel: List of extracted intelligence objects
        
    Returns:
        Tuple of (critical_alerts, action_items)
        
    Requirements: 6.1, 6.2, 6.3, 6.4
    """
    critical_alerts = []
    action_items = []
    
    # Track seen information for consolidation (Requirement 6.4)
    seen_deadlines = set()
    seen_requirements = set()
    
    for intel in extracted_intel:
        url = intel.get('url', '')
        
        # Check for compliance deadlines (Requirement 6.1, 6.2)
        compliance_deadline = intel.get('compliance_deadline')
        if compliance_deadline and compliance_deadline not in seen_deadlines:
            seen_deadlines.add(compliance_deadline)
            
            alert = {
                'type': 'compliance_deadline',
                'description': f"Compliance deadline: {compliance_deadline}",
                'deadline': compliance_deadline,
                'severity': _determine_severity(compliance_deadline),
                'source_urls': [url]
            }
            critical_alerts.append(alert)
        
        # Check for penalties/enforcement actions (Requirement 6.1, 6.2)
        penalties = intel.get('penalties')
        if penalties:
            alert = {
                'type': 'enforcement_action',
                'description': penalties,
                'deadline': None,
                'severity': 'high',
                'source_urls': [url]
            }
            critical_alerts.append(alert)
        
        # Extract action items from key requirements (Requirement 6.3)
        key_requirements = intel.get('key_requirements', [])
        for requirement in key_requirements:
            if requirement and requirement not in seen_requirements:
                seen_requirements.add(requirement)
                action_items.append(requirement)
        
        # Extract action items from operational changes (Requirement 6.3)
        operational_changes = intel.get('operational_changes', [])
        for change in operational_changes:
            if change and change not in seen_requirements:
                seen_requirements.add(change)
                action_items.append(f"Implement: {change}")
    
    return critical_alerts, action_items


def _determine_severity(deadline_str: Optional[str]) -> str:
    """
    Determine severity level based on deadline proximity.
    
    Args:
        deadline_str: Deadline string in ISO format or None
        
    Returns:
        Severity level: 'high', 'medium', or 'low'
    """
    if not deadline_str:
        return 'medium'
    
    try:
        # Parse deadline
        deadline = datetime.fromisoformat(deadline_str.replace('Z', '+00:00'))
        now = datetime.now(deadline.tzinfo) if deadline.tzinfo else datetime.now()
        
        # Calculate days until deadline
        days_until = (deadline - now).days
        
        if days_until < 30:
            return 'high'
        elif days_until < 90:
            return 'medium'
        else:
            return 'low'
    except (ValueError, AttributeError):
        # If parsing fails, default to medium
        return 'medium'
