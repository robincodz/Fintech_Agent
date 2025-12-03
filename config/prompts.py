"""
Gemini API Prompt Templates

This module contains all prompt templates used for interacting with the Gemini API
throughout the fintech intelligence workflow.
"""

# Query Understanding Prompt
QUERY_UNDERSTANDING_PROMPT = """You are a financial intelligence analyst specializing in:
- Financial regulations and compliance updates
- Cryptocurrency and blockchain legislation
- AI/ML regulations in finance
- Banking and payment system laws
- Cross-border regulatory changes

Parse this query: "{query}"

Extract and return JSON with the following structure:
{{
  "original_query": "{query}",
  "intent": "string describing what the user wants to know",
  "topic": "string describing the main subject",
  "category": "one of: regulatory, crypto_blockchain, ai_ml, banking, markets, legal",
  "time_range": "string describing time period (e.g., 'last 30 days', '2024', 'recent')",
  "quantity": "integer for number of results desired (default: 5)",
  "jurisdictions": ["list of jurisdictions mentioned: US, EU, UK, Singapore, Hong Kong, Japan, Australia"],
  "keywords": ["list of key terms and phrases"]
}}

Prioritize official sources and flag jurisdictional differences.
Return ONLY valid JSON, no additional text.
"""

# Content Extraction Prompt
CONTENT_EXTRACTION_PROMPT = """Extract structured financial intelligence from this article.

Article Title: {title}
Article URL: {url}
Article Text: {article_text}

Extract the following information and return as JSON:

{{
  "regulatory_body": "name of regulatory authority or null",
  "jurisdiction": "country/region or null",
  "effective_date": "date when regulation takes effect (ISO format) or null",
  "compliance_deadline": "deadline for compliance (ISO format) or null",
  "entities_affected": ["list of affected entities: banks, fintechs, crypto firms, etc."],
  "key_requirements": ["list of main requirements or changes"],
  "penalties": "description of penalties/enforcement actions or null",
  "operational_changes": ["list of operational changes required"],
  "cost_implications": "description of cost impacts or null",
  "related_regulations": ["list of related regulations or laws"]
}}

CRITICAL INFORMATION TO PRIORITIZE:
- Regulatory body/authority involved
- Jurisdiction (country/region)
- Effective date or timeline
- Compliance deadline (if any)
- Entities affected (banks, fintechs, crypto firms)
- Key requirements or changes
- Penalties/enforcement actions

BUSINESS IMPACT:
- Operational changes required
- Cost implications
- Competitive implications
- Market reaction

CONTEXT:
- Related regulations
- Industry response

Return ONLY valid JSON, no additional text.
If information is not available, use null for strings or empty arrays for lists.
"""

# Intelligence Analysis Prompt
INTELLIGENCE_ANALYSIS_PROMPT = """Analyze the following extracted intelligence and identify critical alerts and action items.

Extracted Intelligence:
{extracted_intel}

Original Query: {original_query}

Identify and return JSON:

{{
  "critical_alerts": [
    {{
      "type": "one of: compliance_deadline, enforcement_action, breaking_change",
      "description": "clear description of the alert",
      "deadline": "ISO date format or null",
      "severity": "one of: high, medium, low",
      "source_urls": ["list of source URLs supporting this alert"]
    }}
  ],
  "action_items": [
    "actionable compliance step 1",
    "actionable compliance step 2"
  ]
}}

FOCUS ON:
- Time-sensitive information (deadlines, enforcement actions)
- Breaking regulatory changes
- Compliance requirements with specific deadlines
- Cross-reference information from multiple sources
- Consolidate duplicate information

SEVERITY GUIDELINES:
- High: Immediate action required, near-term deadlines, significant penalties
- Medium: Action required within months, moderate impact
- Low: Informational, long-term planning

Return ONLY valid JSON, no additional text.
"""

# Report Generation Prompt
REPORT_GENERATION_PROMPT = """Generate a comprehensive financial intelligence report based on the following information.

Original Query: {original_query}
Category: {category}
Jurisdictions: {jurisdictions}

Extracted Intelligence:
{extracted_intel}

Critical Alerts:
{critical_alerts}

Action Items:
{action_items}

Generate a report in markdown format with the following structure:

# Financial Intelligence Report
Generated: {timestamp}
Query: {original_query}

## Executive Summary
[2-3 paragraph overview synthesizing key findings. Include specific citations like [Source: URL]]

## Critical Alerts
[List time-sensitive items with deadlines and severity. Cite sources.]

## Regulatory Updates by Jurisdiction
### [Jurisdiction Name]
[Updates for this jurisdiction with source citations]

[Repeat for each jurisdiction]

## Market Impact Analysis
[Business implications and competitive effects with source citations]

## Compliance Action Items
1. [Action item 1] [Source: URL]
2. [Action item 2] [Source: URL]

## Detailed Findings
[Comprehensive analysis from all sources with citations]

## Sources
1. [Title](URL) - Tier-X Source - domain.com
2. [Title](URL) - Tier-X Source - domain.com

REQUIREMENTS:
- Executive summary must be 2-3 paragraphs
- Group findings by jurisdiction
- Cite specific sources for ALL data and findings using [Source: URL] format
- Include all sources with URL, title, and credibility tier
- Use markdown formatting
- Be specific with dates, deadlines, and regulatory bodies
- Highlight actionable intelligence

Return the complete markdown report.
"""

# Fact-Checking Prompt
FACT_CHECKING_PROMPT = """Verify the accuracy of this financial intelligence report.

Report:
{report}

Original Sources:
{extracted_intel}

CHECK FOR:
1. Date accuracy (effective dates, publication dates, deadlines)
2. Regulatory body names and jurisdictions - verify against source content
3. Cross-reference same news across multiple sources
4. Conflicting information between sources
5. Unverified claims or rumors (single-source information)
6. Numerical data accuracy (fines, percentages, amounts)
7. Legislation status clarity (proposed/passed/enacted)

CRITICAL: Flag anything that could impact financial decisions without proper verification.

Return JSON:
{{
  "verified_report": "corrected report text in markdown if changes needed, or original report if accurate",
  "confidence_score": 0.0-1.0,
  "issues_found": [
    "description of issue 1",
    "description of issue 2"
  ],
  "needs_human_review": true/false
}}

CONFIDENCE SCORING GUIDELINES:
- Start with base score from source quality
- Tier-1 sources: +0.3 each (max 0.6)
- Tier-2 sources: +0.1 each (max 0.2)
- Deduct 0.1 for each issue found
- Deduct 0.05 for each single-source critical alert
- Final score must be between 0.0 and 1.0

HUMAN REVIEW TRIGGERS:
- Confidence score < 0.7
- Critical alerts present
- Conflicting information from credible sources
- Unverified claims about deadlines or penalties

Return ONLY valid JSON, no additional text.
"""

# Search Query Refinement Prompt (for retry scenarios)
SEARCH_REFINEMENT_PROMPT = """The initial search did not return enough high-quality sources.

Original Query: {original_query}
Category: {category}
Jurisdictions: {jurisdictions}
Previous Search Queries: {previous_queries}

Generate 3-5 NEW search queries that:
1. Target official regulatory body websites directly
2. Use more specific regulatory terminology
3. Include jurisdiction-specific regulatory body names
4. Focus on official announcements and press releases

Return JSON:
{{
  "refined_queries": [
    "refined query 1",
    "refined query 2",
    "refined query 3"
  ]
}}

Return ONLY valid JSON, no additional text.
"""
