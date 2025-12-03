"""
Demo script for Email Delivery Agent

This script demonstrates the email delivery functionality by creating
a sample report and sending it via email.

To run this demo:
1. Ensure your .env file has valid SendGrid credentials
2. Run: python demo_email_delivery.py
"""

from agents.email_delivery import email_delivery_agent
from workflow import FintechAgentState


def create_sample_state() -> FintechAgentState:
    """Create a sample state with a complete report."""
    return {
        'query': 'Recent AI regulations in the EU',
        'structured_query': {
            'original_query': 'Recent AI regulations in the EU',
            'intent': 'gather intelligence on AI regulations',
            'topic': 'AI regulations',
            'category': 'ai_ml',
            'time_range': 'last 6 months',
            'quantity': 5,
            'jurisdictions': ['EU'],
            'keywords': ['AI', 'regulations', 'EU', 'compliance']
        },
        'category': 'ai_ml',
        'jurisdictions': ['EU'],
        'search_queries': [
            'EU AI Act regulations 2024',
            'European Banking Authority AI guidelines',
            'AI compliance requirements Europe'
        ],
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
                    'Transparency requirements for AI decisions',
                    'Human oversight mechanisms',
                    'Data governance frameworks'
                ],
                'penalties': 'Up to €35 million or 7% of global annual turnover',
                'operational_changes': [
                    'Implement AI governance framework',
                    'Establish AI risk management processes',
                    'Create transparency documentation'
                ],
                'cost_implications': 'Significant compliance costs expected, estimated €500K-€2M for mid-sized institutions',
                'related_regulations': ['GDPR', 'MiCA', 'DORA']
            },
            {
                'url': 'https://reuters.com/eu-ai-act-2024',
                'title': 'EU AI Act Enters Into Force',
                'source_domain': 'reuters.com',
                'credibility_score': 7,
                'regulatory_body': 'European Commission',
                'jurisdiction': 'EU',
                'effective_date': '2024-08-01',
                'compliance_deadline': None,
                'entities_affected': ['all AI providers', 'financial institutions'],
                'key_requirements': ['Compliance with AI Act provisions'],
                'penalties': None,
                'operational_changes': ['Update AI systems for compliance'],
                'cost_implications': None,
                'related_regulations': []
            },
            {
                'url': 'https://ft.com/ai-banking-regulations',
                'title': 'Banks Face New AI Compliance Requirements',
                'source_domain': 'ft.com',
                'credibility_score': 7,
                'regulatory_body': None,
                'jurisdiction': 'EU',
                'effective_date': None,
                'compliance_deadline': None,
                'entities_affected': ['banks', 'investment firms'],
                'key_requirements': ['AI model validation', 'Explainability requirements'],
                'penalties': None,
                'operational_changes': ['Enhance AI model documentation'],
                'cost_implications': 'Additional compliance staff required',
                'related_regulations': ['Basel III', 'CRD IV']
            }
        ],
        'critical_alerts': [
            {
                'type': 'compliance_deadline',
                'description': 'EU AI Act compliance deadline approaching - institutions must be fully compliant by August 2026',
                'deadline': '2026-08-01',
                'severity': 'high',
                'source_urls': ['https://eba.europa.eu/ai-act']
            },
            {
                'type': 'breaking_change',
                'description': 'New transparency requirements for AI-driven credit decisions',
                'deadline': None,
                'severity': 'medium',
                'source_urls': ['https://eba.europa.eu/ai-act', 'https://ft.com/ai-banking-regulations']
            }
        ],
        'action_items': [
            'Conduct comprehensive AI risk assessment across all systems',
            'Implement transparency measures for AI-driven decisions',
            'Establish human oversight mechanisms for high-risk AI applications',
            'Create AI governance framework and documentation',
            'Budget for compliance costs (€500K-€2M estimated)',
            'Train staff on new AI compliance requirements'
        ],
        'report': """# Financial Intelligence Report
Generated: 2024-12-03 14:30:00
Query: Recent AI regulations in the EU

## Executive Summary

This intelligence report analyzes 3 sources across EU, including 1 Tier-1 regulatory sources. The analysis identified 2 critical alerts requiring attention. The EU AI Act has officially entered into force as of August 2024, establishing comprehensive requirements for AI systems used in financial services.

Among the critical alerts, 1 are classified as high severity, indicating immediate action may be required. The compliance deadline of August 2026 requires financial institutions to implement significant operational changes including AI governance frameworks, risk management processes, and transparency mechanisms. Estimated compliance costs range from €500K to €2M for mid-sized institutions.

Organizations should begin planning immediately to meet the 2026 deadline. Key priorities include conducting AI risk assessments, establishing governance frameworks, and implementing transparency requirements. All findings are supported by citations to authoritative sources including the European Banking Authority and major financial news outlets.

## Critical Alerts

### Alert 1: Compliance Deadline
**Severity:** HIGH
**Deadline:** 2026-08-01
**Description:** EU AI Act compliance deadline approaching - institutions must be fully compliant by August 2026
**Sources:** https://eba.europa.eu/ai-act

### Alert 2: Breaking Change
**Severity:** MEDIUM
**Description:** New transparency requirements for AI-driven credit decisions
**Sources:** https://eba.europa.eu/ai-act, https://ft.com/ai-banking-regulations

## Regulatory Updates by Jurisdiction

### European Union

**EU AI Act Implementation Guidelines**
- Regulatory Body: European Banking Authority
- Effective Date: 2024-08-01
- Key Requirements: Risk assessment for AI systems; Transparency requirements for AI decisions; Human oversight mechanisms; Data governance frameworks
- Penalties: Up to €35 million or 7% of global annual turnover
- [Source: https://eba.europa.eu/ai-act]

**EU AI Act Enters Into Force**
- Regulatory Body: European Commission
- Effective Date: 2024-08-01
- Key Requirements: Compliance with AI Act provisions
- [Source: https://reuters.com/eu-ai-act-2024]

**Banks Face New AI Compliance Requirements**
- Key Requirements: AI model validation; Explainability requirements
- Operational Changes: Enhance AI model documentation
- [Source: https://ft.com/ai-banking-regulations]

## Market Impact Analysis

The EU AI Act represents the most comprehensive AI regulation globally, with significant implications for financial institutions. The regulation establishes a risk-based approach, with high-risk AI systems (including credit scoring and fraud detection) subject to stringent requirements.

**Operational Impact:**
- Implementation of AI governance frameworks required
- Enhanced documentation and transparency measures
- Human oversight mechanisms for high-risk applications
- Ongoing monitoring and validation processes

**Financial Impact:**
- Compliance costs estimated at €500K-€2M for mid-sized institutions
- Additional staffing requirements for AI compliance roles
- Potential system upgrades and modifications
- Legal and consulting expenses

**Competitive Implications:**
- Early adopters may gain competitive advantage
- Smaller institutions may face disproportionate compliance burden
- Potential consolidation in fintech sector
- Innovation may be impacted by regulatory requirements

## Compliance Action Items

1. Conduct comprehensive AI risk assessment across all systems [Source: https://eba.europa.eu/ai-act]
2. Implement transparency measures for AI-driven decisions [Source: https://eba.europa.eu/ai-act]
3. Establish human oversight mechanisms for high-risk AI applications [Source: https://eba.europa.eu/ai-act]
4. Create AI governance framework and documentation [Source: https://eba.europa.eu/ai-act]
5. Budget for compliance costs (€500K-€2M estimated) [Source: https://eba.europa.eu/ai-act]
6. Train staff on new AI compliance requirements [Source: https://ft.com/ai-banking-regulations]

## Detailed Findings

### Finding 1: EU AI Act Implementation Guidelines
**Source:** eba.europa.eu (Tier-1)
**URL:** https://eba.europa.eu/ai-act

**Regulatory Body:** European Banking Authority
**Jurisdiction:** EU
**Effective Date:** 2024-08-01
**Compliance Deadline:** 2026-08-01

**Entities Affected:** banks, fintechs, AI providers

**Key Requirements:**
- Risk assessment for AI systems
- Transparency requirements for AI decisions
- Human oversight mechanisms
- Data governance frameworks

**Penalties:** Up to €35 million or 7% of global annual turnover

**Operational Changes:**
- Implement AI governance framework
- Establish AI risk management processes
- Create transparency documentation

**Cost Implications:** Significant compliance costs expected, estimated €500K-€2M for mid-sized institutions

**Related Regulations:** GDPR, MiCA, DORA

### Finding 2: EU AI Act Enters Into Force
**Source:** reuters.com (Tier-2)
**URL:** https://reuters.com/eu-ai-act-2024

**Regulatory Body:** European Commission
**Jurisdiction:** EU
**Effective Date:** 2024-08-01

**Entities Affected:** all AI providers, financial institutions

**Key Requirements:**
- Compliance with AI Act provisions

**Operational Changes:**
- Update AI systems for compliance

### Finding 3: Banks Face New AI Compliance Requirements
**Source:** ft.com (Tier-2)
**URL:** https://ft.com/ai-banking-regulations

**Jurisdiction:** EU

**Entities Affected:** banks, investment firms

**Key Requirements:**
- AI model validation
- Explainability requirements

**Operational Changes:**
- Enhance AI model documentation

**Cost Implications:** Additional compliance staff required

**Related Regulations:** Basel III, CRD IV

## Sources

1. [EU AI Act Implementation Guidelines](https://eba.europa.eu/ai-act) - Tier-1 Source - eba.europa.eu
2. [EU AI Act Enters Into Force](https://reuters.com/eu-ai-act-2024) - Tier-2 Source - reuters.com
3. [Banks Face New AI Compliance Requirements](https://ft.com/ai-banking-regulations) - Tier-2 Source - ft.com

## Confidence Assessment

Total Sources: 3
Tier-1 Sources: 1
""",
        'verified_report': '',
        'confidence_score': 0.75,
        'issues_found': [],
        'needs_human_review': False,
        'email_sent': False,
        'errors': [],
        'retry_count': 0
    }


def main():
    """Run the email delivery demo."""
    print("=" * 70)
    print("Email Delivery Agent Demo")
    print("=" * 70)
    print()
    
    # Create sample state
    print("Creating sample intelligence report state...")
    state = create_sample_state()
    
    print(f"Report length: {len(state['report'])} characters")
    print(f"Category: {state['category']}")
    print(f"Confidence Score: {state['confidence_score']}")
    print(f"Critical Alerts: {len(state['critical_alerts'])}")
    print(f"Sources: {len(state['extracted_intel'])}")
    print()
    
    # Run email delivery agent
    print("Sending email via SendGrid...")
    result_state = email_delivery_agent(state)
    
    # Display results
    print()
    print("=" * 70)
    print("Results")
    print("=" * 70)
    
    if result_state['email_sent']:
        print("✅ Email sent successfully!")
        print()
        print("The recipient should receive an email with:")
        print("  - Subject: Financial Intelligence Alert - Ai Ml - [current date]")
        print("  - Executive summary")
        print("  - 2 critical alerts")
        print("  - 6 action items")
        print("  - Full report with 3 sources")
        print("  - Confidence score: 0.75")
    else:
        print("❌ Email delivery failed")
        if result_state['errors']:
            print()
            print("Errors:")
            for error in result_state['errors']:
                print(f"  - {error.get('error', 'Unknown error')}")
    
    print()
    print("=" * 70)


if __name__ == '__main__':
    main()
