# Design Document

## Overview

The Fintech Intelligence Agent is a multi-agent system orchestrated by LangGraph that automates financial intelligence gathering. The system processes natural language queries, executes targeted web searches, extracts and analyzes content from credible sources, and generates comprehensive intelligence reports delivered via email.

The architecture follows a pipeline pattern where each specialized agent performs a discrete task and passes enriched data to the next agent through a shared state object. The system emphasizes source credibility, fact verification, and actionable intelligence for fintech compliance and regulatory analysis.

**Key Design Principles:**
- **Modularity**: Each agent is independent and testable
- **Reliability**: Graceful error handling with retry logic
- **Credibility**: Source prioritization based on authority tiers
- **Traceability**: All findings cite original sources
- **Efficiency**: API usage optimized within free tier limits

## Architecture

### High-Level Architecture

```mermaid
graph TD
    A[User Query] --> B[Query Understanding Agent]
    B --> C[Search Strategy Agent]
    C --> D[Search Execution Agent]
    D --> E[Source Prioritization Agent]
    E --> F{Enough Quality Sources?}
    F -->|No & Retries < 2| C
    F -->|Yes| G[Content Extraction Agent]
    G --> H[Intelligence Analysis Agent]
    H --> I[Report Generation Agent]
    I --> J[Fact-Checking Agent]
    J --> K{Confidence > 0.7?}
    K -->|No| L[Flag for Human Review]
    K -->|Yes| M[Email Delivery Agent]
    L --> M
    M --> N[Report Delivered]
```

### Technology Stack

- **LangGraph**: State machine orchestration and agent workflow management
- **Google Gemini 2.5 Flash**: LLM for natural language understanding, extraction, and generation (1500 requests/day free tier)
- **Google Custom Search API**: Web search execution (100 searches/day free tier)
- **SendGrid API**: Email delivery (100 emails/day free tier)
- **BeautifulSoup4**: HTML parsing and content extraction
- **Newspaper3k**: Article extraction and text processing
- **Python 3.10+**: Runtime environment

### State Management

LangGraph maintains a shared state object that flows through all agents:

```python
class FintechAgentState(TypedDict):
    # Input
    query: str
    
    # Query Understanding
    structured_query: dict
    category: str
    jurisdictions: List[str]
    
    # Search Phase
    search_queries: List[str]
    raw_search_results: List[dict]
    prioritized_results: List[dict]
    
    # Extraction Phase
    extracted_intel: List[dict]
    
    # Analysis Phase
    critical_alerts: List[dict]
    action_items: List[str]
    
    # Report Phase
    report: str
    verified_report: str
    confidence_score: float
    issues_found: List[str]
    needs_human_review: bool
    
    # Delivery
    email_sent: bool
    
    # Error Handling
    errors: List[str]
    retry_count: int
```

## Components and Interfaces

### 1. Query Understanding Agent

**Purpose**: Parse natural language queries into structured format

**Input**: 
- `state['query']`: Raw user query string

**Processing**:
- Calls Gemini API with fintech-specialized prompt
- Extracts intent, topic, category, time range, quantity, keywords
- Identifies jurisdictions (US, EU, UK, Singapore, Hong Kong, Japan, Australia)
- Classifies into categories: regulatory, crypto_blockchain, ai_ml, banking, markets, legal

**Output**:
- Updates `state['structured_query']` with parsed object
- Updates `state['category']` and `state['jurisdictions']`

**Interface**:
```python
def query_understanding_agent(state: FintechAgentState) -> FintechAgentState:
    """Parse user query into structured format"""
    pass
```

**Prompt Template**:
```
You are a financial intelligence analyst specializing in:
- Financial regulations and compliance updates
- Cryptocurrency and blockchain legislation
- AI/ML regulations in finance
- Banking and payment system laws
- Cross-border regulatory changes

Parse this query: "{query}"

Extract and return JSON:
{
  "original_query": str,
  "intent": str,
  "topic": str,
  "category": str (one of: regulatory, crypto_blockchain, ai_ml, banking, markets, legal),
  "time_range": str,
  "quantity": int,
  "jurisdictions": List[str],
  "keywords": List[str]
}

Prioritize official sources and flag jurisdictional differences.
```

### 2. Search Strategy Agent

**Purpose**: Generate multiple targeted search queries for comprehensive coverage

**Input**:
- `state['structured_query']`
- `state['category']`
- `state['jurisdictions']`

**Processing**:
- Creates base search query from topic and time range
- Generates jurisdiction-specific variants for each identified jurisdiction
- Adds regulatory-focused variations for regulatory/ai_ml categories
- Limits to 5-10 queries to stay within API limits

**Output**:
- Updates `state['search_queries']` with list of query strings

**Interface**:
```python
def search_strategy_agent(state: FintechAgentState) -> FintechAgentState:
    """Generate targeted search queries"""
    pass
```

**Query Generation Logic**:
```python
queries = []
base_query = f"{topic} {time_range}"
queries.append(base_query)

# Add regulatory variant
if category in ['regulatory', 'ai_ml']:
    queries.append(f"{base_query} regulatory updates")

# Add jurisdiction-specific queries
for jurisdiction in jurisdictions:
    regulatory_body = JURISDICTION_BODIES.get(jurisdiction)
    queries.append(f"{regulatory_body} {topic} {time_range}")

return queries[:10]  # Limit to 10
```

### 3. Search Execution Agent

**Purpose**: Execute searches and retrieve results

**Input**:
- `state['search_queries']`

**Processing**:
- Executes each query using Google Custom Search API
- Retrieves top 5 results per query
- Extracts title, URL, snippet, publish date, source domain
- Deduplicates by URL
- Handles API errors and rate limits

**Output**:
- Updates `state['raw_search_results']` with list of result objects

**Interface**:
```python
def search_execution_agent(state: FintechAgentState) -> FintechAgentState:
    """Execute web searches via Custom Search API"""
    pass
```

**Result Object Structure**:
```python
{
    "title": str,
    "url": str,
    "snippet": str,
    "source_domain": str,
    "publish_date": str
}
```

### 4. Source Prioritization Agent

**Purpose**: Rank results by credibility and relevance

**Input**:
- `state['raw_search_results']`
- `state['category']`

**Processing**:
- Assigns credibility scores based on source domain:
  - Tier-1 (Score 10): Official regulatory sources (sec.gov, fca.org.uk, eba.europa.eu, mas.gov.sg)
  - Tier-2 (Score 7): Major financial news (bloomberg.com, reuters.com, wsj.com, ft.com)
  - Tier-3 (Score 5): Professional analysis (lexology.com, pwc.com, deloitte.com)
  - Other (Score 1): Remaining sources
- Sorts by credibility score descending
- Selects top N results based on original query quantity

**Output**:
- Updates `state['prioritized_results']` with scored and sorted results

**Interface**:
```python
def source_prioritization_agent(state: FintechAgentState) -> FintechAgentState:
    """Prioritize sources by credibility"""
    pass
```

**Credibility Configuration**:
```python
TRUSTED_SOURCES = {
    "tier_1": [
        "sec.gov", "federalreserve.gov", "fdic.gov", "occ.gov",
        "fca.org.uk", "eba.europa.eu", "esma.europa.eu",
        "mas.gov.sg", "hkma.gov.hk", "finra.org"
    ],
    "tier_2": [
        "bloomberg.com", "reuters.com", "wsj.com", "ft.com",
        "coindesk.com", "theblockcrypto.com", "cnbc.com"
    ],
    "tier_3": [
        "lexology.com", "jdsupra.com", "pwc.com", "deloitte.com",
        "ey.com", "kpmg.com"
    ]
}
```

### 5. Content Extraction Agent

**Purpose**: Fetch full content and extract structured intelligence

**Input**:
- `state['prioritized_results']`

**Processing**:
- Fetches full HTML content using requests library
- Extracts article text using BeautifulSoup4/Newspaper3k
- Calls Gemini API to extract structured information
- Handles extraction failures gracefully

**Output**:
- Updates `state['extracted_intel']` with enriched content objects

**Interface**:
```python
def content_extraction_agent(state: FintechAgentState) -> FintechAgentState:
    """Extract full content and structured intelligence"""
    pass
```

**Extraction Prompt Template**:
```
Extract the following from this article:

CRITICAL INFORMATION:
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

Article text: {article_text}

Return as JSON with clear sections.
```

**Extracted Intelligence Object**:
```python
{
    "url": str,
    "title": str,
    "source_domain": str,
    "credibility_score": int,
    "regulatory_body": str,
    "jurisdiction": str,
    "effective_date": str,
    "compliance_deadline": str,
    "entities_affected": List[str],
    "key_requirements": List[str],
    "penalties": str,
    "operational_changes": List[str],
    "cost_implications": str,
    "related_regulations": List[str]
}
```

### 6. Intelligence Analysis Agent

**Purpose**: Identify critical alerts and action items

**Input**:
- `state['extracted_intel']`

**Processing**:
- Identifies time-sensitive information (deadlines, enforcement actions)
- Flags breaking regulatory changes
- Extracts compliance action items
- Assesses business impact severity
- Cross-references information across sources

**Output**:
- Updates `state['critical_alerts']` and `state['action_items']`

**Interface**:
```python
def intelligence_analysis_agent(state: FintechAgentState) -> FintechAgentState:
    """Analyze intelligence and identify critical items"""
    pass
```

**Critical Alert Object**:
```python
{
    "type": str,  # compliance_deadline, enforcement_action, breaking_change
    "description": str,
    "deadline": str,  # ISO date format
    "severity": str,  # high, medium, low
    "source_urls": List[str]
}
```

### 7. Report Generation Agent

**Purpose**: Synthesize all information into structured report

**Input**:
- `state['extracted_intel']`
- `state['critical_alerts']`
- `state['action_items']`
- `state['structured_query']`

**Processing**:
- Calls Gemini API with report generation prompt
- Creates executive summary (2-3 paragraphs)
- Organizes findings by jurisdiction
- Lists critical alerts with deadlines
- Details compliance action items
- Provides market impact analysis
- Includes all sources with credibility scores and citations

**Output**:
- Updates `state['report']` with markdown-formatted report

**Interface**:
```python
def report_generation_agent(state: FintechAgentState) -> FintechAgentState:
    """Generate comprehensive intelligence report"""
    pass
```

**Report Structure**:
```markdown
# Financial Intelligence Report
Generated: {timestamp}
Query: {original_query}

## Executive Summary
{2-3 paragraph overview with source citations}

## Critical Alerts
{Time-sensitive items with deadlines and source citations}

## Regulatory Updates by Jurisdiction
### United States
{US updates with source citations}

### European Union
{EU updates with source citations}

## Market Impact Analysis
{Business implications with source citations}

## Compliance Action Items
1. {Action item 1} [Source: URL]
2. {Action item 2} [Source: URL]

## Detailed Findings
{Comprehensive analysis from all sources with citations}

## Sources
1. [Title](URL) - Tier-1 Source - {domain}
2. [Title](URL) - Tier-2 Source - {domain}

## Confidence Assessment
Overall Confidence: {score}
Tier-1 Sources: {count}
```

### 8. Fact-Checking Agent

**Purpose**: Verify report accuracy and flag uncertainties

**Input**:
- `state['report']`
- `state['extracted_intel']`

**Processing**:
- Verifies dates (effective dates, publication dates)
- Confirms regulatory body names and jurisdictions
- Cross-references facts across multiple sources
- Identifies conflicting information
- Flags unverified claims or single-source information
- Verifies numerical data (fines, costs, percentages)
- Checks legislation status (proposed/passed/enacted)
- Calculates confidence score (0-1)

**Output**:
- Updates `state['verified_report']`, `state['confidence_score']`, `state['issues_found']`, `state['needs_human_review']`

**Interface**:
```python
def fact_checking_agent(state: FintechAgentState) -> FintechAgentState:
    """Verify report accuracy and calculate confidence"""
    pass
```

**Verification Prompt Template**:
```
Verify this financial intelligence report:

CHECK FOR:
1. Date accuracy (effective dates, publication dates)
2. Regulatory body names and jurisdictions
3. Cross-reference same news across sources
4. Conflicting information
5. Unverified claims or rumors
6. Numerical data accuracy (fines, percentages)
7. Legislation status clarity (proposed/passed/enacted)

CRITICAL: Flag anything that could impact financial decisions without proper verification.

Report: {report}
Sources: {extracted_intel}

Return JSON:
{
  "verified_report": str,
  "confidence_score": float (0-1),
  "issues_found": List[str],
  "needs_human_review": bool
}
```

**Confidence Score Calculation**:
```python
score = 0.0
# Base score from source quality
tier_1_count = sum(1 for intel in extracted_intel if intel['credibility_score'] == 10)
tier_2_count = sum(1 for intel in extracted_intel if intel['credibility_score'] == 7)
score += min(tier_1_count * 0.3, 0.6)  # Max 0.6 from tier-1
score += min(tier_2_count * 0.1, 0.2)  # Max 0.2 from tier-2

# Deduct for issues
score -= len(issues_found) * 0.1

# Deduct for single-source critical alerts
single_source_alerts = [a for a in critical_alerts if len(a['source_urls']) == 1]
score -= len(single_source_alerts) * 0.05

return max(0.0, min(1.0, score))
```

### 9. Email Delivery Agent

**Purpose**: Format and send report via email

**Input**:
- `state['verified_report']`
- `state['confidence_score']`
- `state['needs_human_review']`
- `state['critical_alerts']`
- `state['extracted_intel']`

**Processing**:
- Formats report for email (HTML and plain text)
- Creates subject line with category and date
- Adds metadata footer (confidence score, source count)
- Sends via Gmail SMTP
- Handles delivery errors

**Output**:
- Updates `state['email_sent']`

**Interface**:
```python
def email_delivery_agent(state: FintechAgentState) -> FintechAgentState:
    """Send report via email"""
    pass
```

**Email Template**:
```
Subject: Financial Intelligence Alert - {category} - {date}

{executive_summary}

🚨 CRITICAL ALERTS ({alert_count})
{critical_alerts}

📋 ACTION ITEMS
{action_items}

📊 FULL REPORT
{full_report_text}

---
Confidence Score: {confidence_score}
Sources Analyzed: {source_count}
Tier-1 Sources: {tier1_count}

This is an automated intelligence report.
```

## Data Models

### StructuredQuery
```python
@dataclass
class StructuredQuery:
    original_query: str
    intent: str
    topic: str
    category: str  # regulatory, crypto_blockchain, ai_ml, banking, markets, legal
    time_range: str
    quantity: int
    jurisdictions: List[str]
    keywords: List[str]
```

### SearchResult
```python
@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str
    source_domain: str
    publish_date: str
    credibility_score: int = 1
```

### ExtractedIntelligence
```python
@dataclass
class ExtractedIntelligence:
    url: str
    title: str
    source_domain: str
    credibility_score: int
    regulatory_body: Optional[str]
    jurisdiction: Optional[str]
    effective_date: Optional[str]
    compliance_deadline: Optional[str]
    entities_affected: List[str]
    key_requirements: List[str]
    penalties: Optional[str]
    operational_changes: List[str]
    cost_implications: Optional[str]
    related_regulations: List[str]
```

### CriticalAlert
```python
@dataclass
class CriticalAlert:
    type: str  # compliance_deadline, enforcement_action, breaking_change
    description: str
    deadline: Optional[str]  # ISO date format
    severity: str  # high, medium, low
    source_urls: List[str]
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property 1: Query parsing completeness
*For any* user query string, the parsed output should contain all required fields: original_query, intent, topic, category, time_range, quantity, jurisdictions, and keywords.
**Validates: Requirements 1.1, 1.4**

### Property 2: Category classification validity
*For any* parsed query, the category field should be exactly one of the six valid values: regulatory, crypto_blockchain, ai_ml, banking, markets, or legal.
**Validates: Requirements 1.2**

### Property 3: Jurisdiction extraction accuracy
*For any* query containing geographic region names, all mentioned jurisdictions (US, EU, UK, Singapore, Hong Kong, Japan, Australia) should be identified in the output.
**Validates: Requirements 1.3**

### Property 4: API retry behavior
*For any* API failure where retry_count is less than three, the system should attempt a retry and increment retry_count.
**Validates: Requirements 1.5, 10.2**

### Property 5: Search query count bounds
*For any* structured query object, the number of generated search queries should be between 5 and 10 inclusive.
**Validates: Requirements 2.1**

### Property 6: Jurisdiction-specific query generation
*For any* regulatory query with N identified jurisdictions, at least N jurisdiction-specific search queries should be generated.
**Validates: Requirements 2.2**

### Property 7: Regulatory query targeting
*For any* query with category "regulatory" or "ai_ml", at least one generated search query should reference official regulatory bodies.
**Validates: Requirements 2.3**

### Property 8: Search query uniqueness
*For any* set of generated search queries, all queries should be unique (no duplicates).
**Validates: Requirements 2.5**

### Property 9: URL deduplication
*For any* set of search results, each URL should appear at most once in the final output.
**Validates: Requirements 3.3**

### Property 10: Search result completeness
*For any* search result, it should contain all required fields: title, URL, snippet, publish_date, and source_domain.
**Validates: Requirements 3.2, 3.5**

### Property 11: Credibility score assignment
*For any* search result, the credibility score should be 10 for Tier-1 sources, 7 for Tier-2 sources, 5 for Tier-3 sources, and 1 for unlisted sources.
**Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5**

### Property 12: Credibility-based sorting
*For any* list of scored search results, the output should be sorted in descending order by credibility score.
**Validates: Requirements 4.6**

### Property 13: Quality threshold retry trigger
*For any* regulatory or ai_ml query with fewer than two Tier-1 sources and retry_count less than two, the system should trigger additional search execution.
**Validates: Requirements 4.7**

### Property 14: Extraction error resilience
*For any* content extraction failure on a single URL, the system should continue processing remaining URLs without halting.
**Validates: Requirements 5.4, 10.4**

### Property 15: Extracted intelligence structure
*For any* successfully extracted content, the output should contain all required intelligence fields: regulatory_body, jurisdiction, effective_date, compliance_deadline, entities_affected, key_requirements, penalties, operational_changes, cost_implications, and related_regulations.
**Validates: Requirements 5.3, 5.5**

### Property 16: Critical alert structure
*For any* detected compliance deadline, the corresponding critical alert should contain type, description, deadline, and severity fields.
**Validates: Requirements 6.2**

### Property 17: Information consolidation
*For any* information appearing in multiple sources, the system should consolidate rather than duplicate the findings.
**Validates: Requirements 6.4**

### Property 18: Executive summary length
*For any* generated report, the executive summary should contain between 2 and 3 paragraphs.
**Validates: Requirements 7.2**

### Property 19: Jurisdiction-based organization
*For any* report containing findings from multiple jurisdictions, the findings should be grouped into jurisdiction-specific sections.
**Validates: Requirements 7.3**

### Property 20: Source citation completeness
*For any* data point or finding in the report, there should be a citation to the specific source (URL, title, credibility tier) from which it originated.
**Validates: Requirements 7.6, 7.7**

### Property 21: Markdown format validity
*For any* generated report, the output should be valid markdown that can be parsed without errors.
**Validates: Requirements 7.8**

### Property 22: Conflict detection
*For any* fact that appears differently across multiple sources, the system should flag the conflict in the issues_found list.
**Validates: Requirements 8.4**

### Property 23: Single-source flagging
*For any* critical claim supported by only one source, the system should flag it during fact-checking.
**Validates: Requirements 8.5**

### Property 24: Confidence score bounds
*For any* fact-checking process, the calculated confidence score should be between 0.0 and 1.0 inclusive.
**Validates: Requirements 8.6**

### Property 25: Human review trigger
*For any* report where confidence_score is less than 0.7 OR critical_alerts is non-empty, needs_human_review should be set to true.
**Validates: Requirements 8.7**

### Property 26: Email format completeness
*For any* verified report, the formatted email should include executive summary, critical alerts count, action items, full report text, confidence score, source count, and Tier-1 source count.
**Validates: Requirements 9.3, 9.4**

### Property 27: Email subject format
*For any* formatted email, the subject line should contain both the query category and the current date.
**Validates: Requirements 9.2**

### Property 28: Delivery status tracking
*For any* successful email delivery, the email_sent field in state should be set to true.
**Validates: Requirements 9.6**

### Property 29: Error logging completeness
*For any* error encountered by any agent, there should be a corresponding log entry containing timestamp and context.
**Validates: Requirements 10.1**

### Property 30: Retry limit enforcement
*For any* operation where retry_count equals three, no additional retry should be attempted.
**Validates: Requirements 10.3**

### Property 31: Workflow completion display
*For any* completed workflow, the terminal should display both the confidence score and recipient email address.
**Validates: Requirements 11.3**

### Property 32: Human review warning display
*For any* workflow where needs_human_review is true, the terminal should display a warning message.
**Validates: Requirements 11.4**

### Property 33: State initialization completeness
*For any* workflow initialization, the state object should contain all required fields: query, structured_query, category, jurisdictions, search_queries, raw_search_results, prioritized_results, extracted_intel, critical_alerts, action_items, report, verified_report, confidence_score, issues_found, needs_human_review, email_sent, errors, and retry_count.
**Validates: Requirements 12.1**

### Property 34: State persistence
*For any* completed workflow, the final state should be preserved and accessible for logging and debugging.
**Validates: Requirements 12.4**

## Error Handling

### Error Categories

1. **API Errors**
   - Gemini API failures (rate limits, service unavailable)
   - Custom Search API failures (rate limits, invalid queries)
   - Gmail SMTP failures (authentication, network issues)

2. **Content Extraction Errors**
   - HTTP request failures (timeouts, 404s, connection errors)
   - HTML parsing failures (malformed content)
   - Article extraction failures (no content found)

3. **Data Validation Errors**
   - Invalid query structure
   - Missing required fields
   - Malformed dates or numerical data

### Error Handling Strategy

**Retry Logic**:
```python
def retry_with_backoff(func, max_retries=3, backoff_factor=2):
    """Retry function with exponential backoff"""
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            wait_time = backoff_factor ** attempt
            time.sleep(wait_time)
            state['retry_count'] += 1
```

**Graceful Degradation**:
- If search fails: Use cached results or reduce scope
- If extraction fails for some URLs: Continue with successful extractions
- If Gemini API fails: Use template-based fallback for report generation
- If email fails: Save report to file and log error

**Error Logging**:
```python
def log_error(error: Exception, context: dict):
    """Log error with full context"""
    error_entry = {
        'timestamp': datetime.now().isoformat(),
        'error_type': type(error).__name__,
        'error_message': str(error),
        'context': context,
        'state_snapshot': state.copy()
    }
    state['errors'].append(error_entry)
    logger.error(json.dumps(error_entry))
```

### Conditional Workflow Logic

**Decision Point 1: Search Quality Check**
```python
def should_search_more(state: FintechAgentState) -> str:
    """Determine if additional searches needed"""
    results = state['prioritized_results']
    tier_1_count = sum(1 for r in results if r['credibility_score'] >= 10)
    
    # For regulatory queries, need at least 2 tier-1 sources
    if state['category'] in ['regulatory', 'ai_ml'] and tier_1_count < 2:
        if state['retry_count'] < 2:
            return "search_more"
    
    return "proceed_to_extraction"
```

**Decision Point 2: Human Review Check**
```python
def needs_human_review(state: FintechAgentState) -> str:
    """Determine if human review required"""
    if state['confidence_score'] < 0.7:
        state['needs_human_review'] = True
        return "flag_for_review"
    
    if len(state['critical_alerts']) > 0:
        state['needs_human_review'] = True
        return "flag_for_review"
    
    return "send_email"
```

**Decision Point 3: Error Recovery**
```python
def handle_error(state: FintechAgentState) -> str:
    """Retry logic for failed operations"""
    if state['retry_count'] < 3:
        return "retry"
    else:
        return "send_error_notification"
```

## Testing Strategy

### Unit Testing

Unit tests will verify specific examples and edge cases for each agent:

**Query Understanding Agent Tests**:
- Test parsing of well-formed queries with all components
- Test queries with missing time ranges
- Test queries with multiple jurisdictions
- Test queries with ambiguous categories
- Test empty or malformed queries

**Search Strategy Agent Tests**:
- Test query generation for single jurisdiction
- Test query generation for multiple jurisdictions
- Test query limit enforcement (max 10)
- Test regulatory category special handling

**Source Prioritization Agent Tests**:
- Test credibility scoring for known tier-1 domains
- Test credibility scoring for unknown domains
- Test sorting by credibility score
- Test quality threshold detection

**Content Extraction Agent Tests**:
- Test extraction from well-formed HTML
- Test extraction from malformed HTML
- Test handling of extraction failures
- Test structured information extraction

**Fact-Checking Agent Tests**:
- Test confidence score calculation
- Test conflict detection between sources
- Test single-source flagging
- Test date verification

**Email Delivery Agent Tests**:
- Test email formatting
- Test subject line generation
- Test metadata footer inclusion

### Property-Based Testing

Property-based tests will verify universal properties across all inputs using **Hypothesis** (Python's property-based testing library).

**Configuration**:
- Minimum 100 iterations per property test
- Use custom generators for domain-specific data (queries, URLs, dates)
- Shrinking enabled to find minimal failinamples

**Test Organization**:
- Each property test will be tagged with a comment referencing the design document
- Format: `# Feature: fintech-intelligence-agent, Property {number}: {property_text}`
- Tests will be co-located with implementation in `tests/property_tests/`

**Key Property Tests**:

1. **Query Parsing Properties** (Properties 1-3):
   - Generate random query strings with various structures
   - Verify all required fields present in output
   - Verify category is always valid
   - Verify jurisdiction extraction accuracy

2. **Search Generation Properties** (Properties 5-8):
   - Generate random structured queries
   - Verify query count bounds (5-10)
   - Verify uniqueness of generated queries
   - Verify jurisdiction-specific queries for regulatory topics

3. **Source Prioritization Properties** (Properties 11-12):
   - Generate random search results with various domains
   - Verify correct credibility score assignment
   - Verify sorting by credibility

4. **Deduplication Properties** (Property 9):
   - Generate search results with duplicate URLs
   - Verify each URL appears at most once

5. **Report Generation Properties** (Properties 18-21):
   - Generate random intelligence data
   - Verify executive summary length (2-3 paragraphs)
   - Verify jurisdiction grouping
   - Verify source citations present for all claims
   - Verify markdown validity

6. **Confidence Score Properties** (Properties 24-25):
   - Generate various report scenarios
   - Verify confidence score in [0, 1]
   - Verify human review trigger conditions

7. **State Management Properties** (Properties 33-34):
   - Verify state initialization completeness
   - Verify state persistence after workflow

**Custom Generators**:
```python
from hypothesis import strategies as st

# Generate realistic financial queries
@st.composite
def financial_queries(draw):
    topics = ['AI regulations', 'crypto laws', 'Basel III', 'MiCA']
    time_ranges = ['last week', 'this month', 'Q1 2024']
    jurisdictions = ['US', 'EU', 'UK', 'Singapore']
    
    topic = draw(st.sampled_from(topics))
    time_range = draw(st.sampled_from(time_ranges))
    jurisdiction = draw(st.sampled_from(jurisdictions))
    
    return f"{topic} in {jurisdiction} {time_range}"

# Generate search results with realistic domains
@st.composite
def search_results(draw):
    tier_1 = ['sec.gov', 'fca.org.uk', 'eba.europa.eu']
    tier_2 = ['bloomberg.com', 'reuters.com', 'wsj.com']
    tier_3 = ['lexology.com', 'pwc.com']
    other = ['example.com', 'blog.com']
    
    all_domains = tier_1 + tier_2 + tier_3 + other
    domain = draw(st.sampled_from(all_domains))
    
    return {
        'title': draw(st.text(min_size=10, max_size=100)),
        'url': f'https://{domain}/article',
        'snippet': draw(st.text(min_size=50, max_size=200)),
        'source_domain': domain,
        'publish_date': draw(st.dates()).isoformat()
    }
```

### Integration Testing

Integration tests will verify the complete workflow:

1. **End-to-End Workflow Test**:
   - Submit test query
   - Verify all agents execute in sequence
   - Verify final report generated
   - Verify email sent

2. **Error Recovery Test**:
   - Simulate API failures at various points
   - Verify retry logic
   - Verify graceful degradation

3. **Quality Threshold Test**:
   - Provide search results with insufficient tier-1 sources
   - Verify additional search triggered
   - Verify retry limit respected

### Test Execution

```bash
# Run all tests
pytest tests/

# Run unit tests only
pytest tests/unit/

# Run property tests only
pytest tests/property_tests/

# Run with coverage
pytest --cov=fintech_agent tests/

# Run specific property test
pytest tests/property_tests/test_query_parsing.py::test_property_1_query_parsing_completeness
```

## Configuration Management

### Environment Variables

Required environment variables in `.env`:

```bash
# Gemini API
GOOGLE_API_KEY=your_gemini_api_key

# Custom Search API
GOOGLE_CSE_ID=your_custom_search_engine_id
GOOGLE_CSE_API_KEY=your_search_api_key

# SendGrid API
SENDGRID_API_KEY=your_sendgrid_api_key
SENDGRID_FROM_EMAIL=your_verified_sender@example.com
SENDGRID_FROM_NAME=Fintech Intelligence Agent
RECIPIENT_EMAIL=recipient@example.com

# Optional Configuration
MAX_SEARCH_RESULTS=10
MAX_RETRIES=3
CONFIDENCE_THRESHOLD=0.7
```

### Fintech Configuration

Source credibility tiers and category definitions in `config/fintech_config.py`:

```python
FINTECH_CATEGORIES = {
    "regulatory": ["regulations", "compliance", "SEC", "FINRA", "MiCA", "Basel"],
    "crypto_blockchain": ["crypto", "blockchain", "DeFi", "NFT", "stablecoin", "CBDC"],
    "ai_ml": ["AI regulations", "algorithmic trading", "ML compliance", "AI Act"],
    "banking": ["banking laws", "KYC", "AML", "payment systems"],
    "markets": ["market news", "IPO", "mergers", "acquisitions"],
    "legal": ["legislation", "court rulings", "enforcement actions"]
}

TRUSTED_SOURCES = {
    "tier_1": [
        "sec.gov", "federalreserve.gov", "fdic.gov", "occ.gov",
        "fca.org.uk", "eba.europa.eu", "esma.europa.eu",
        "mas.gov.sg", "hkma.gov.hk", "finra.org"
    ],
    "tier_2": [
        "bloomberg.com", "reuters.com", "wsj.com", "ft.com",
        "coindesk.com", "theblockcrypto.com", "cnbc.com"
    ],
    "tier_3": [
        "lexology.com", "jdsupra.com", "pwc.com", "deloitte.com",
        "ey.com", "kpmg.com"
    ]
}

JURISDICTION_BODIES = {
    "US": "SEC",
    "EU": "EBA ESMA",
    "UK": "FCA",
    "Singapore": "MAS",
    "Hong Kong": "HKMA",
    "Japan": "FSA",
    "Australia": "ASIC"
}

JURISDICTIONS = ["US", "EU", "UK", "Singapore", "Hong Kong", "Japan", "Australia"]
```

### LangGraph Workflow Configuration

```python
from langgraph.graph import StateGraph, END

# Build workflow graph
workflow = StateGraph(FintechAgentState)

# Add nodes (agents)
workflow.add_node("query_understanding", query_understanding_agent)
workflow.add_node("search_strategy", search_strategy_agent)
workflow.add_node("search_execution", search_execution_agent)
workflow.add_node("source_prioritization", source_prioritization_agent)
workflow.add_node("content_extraction", content_extraction_agent)
workflow.add_node("intelligence_analysis", intelligence_analysis_agent)
workflow.add_node("report_generation", report_generation_agent)
workflow.add_node("fact_checking", fact_checking_agent)
workflow.add_node("email_delivery", email_delivery_agent)

# Add edges (workflow flow)
workflow.set_entry_point("query_understanding")
workflow.add_edge("query_understanding", "search_strategy")
workflow.add_edge("search_strategy", "search_execution")
workflow.add_edge("search_execution", "source_prioritization")

# Conditional edge: check if more searches needed
workflow.add_conditional_edges(
    "source_prioritization",
    should_search_more,
    {
        "search_more": "search_strategy",
        "proceed_to_extraction": "content_extraction"
    }
)

workflow.add_edge("content_extraction", "intelligence_analysis")
workflow.add_edge("intelligence_analysis", "report_generation")
workflow.add_edge("report_generation", "fact_checking")

# Conditional edge: check if human review needed
workflow.add_conditional_edges(
    "fact_checking",
    needs_human_review,
    {
        "flag_for_review": "email_delivery",
        "send_email": "email_delivery"
    }
)

workflow.add_edge("email_delivery", END)

# Compile workflow
app = workflow.compile()
```

## Performance Considerations

### API Rate Limits

- **Gemini API**: 1500 requests/day (free tier)
  - Query understanding: 1 request per query
  - Content extraction: 1 request per source (typically 5-10)
  - Report generation: 1 request per query
  - Fact-checking: 1 request per query
  - **Total per query**: ~10-15 requests
  - **Daily capacity**: ~100-150 queries

- **Custom Search API**: 100 searches/day (free tier)
  - Search execution: 5-10 searches per query
  - **Daily capacity**: ~10-20 queries

- **SendGrid API**: 100 emails/day (free tier)
  - Email delivery: 1 email per query
  - **Daily capacity**: 100 queries

**Bottleneck**: Custom Search API (100 searches/day) limits system to ~10-20 queries per day.

### Optimization Strategies

1. **Search Query Optimization**:
   - Prioritize most important jurisdictions
   - Reduce queries for non-regulatory categories
   - Cache search results for similar queries

2. **Content Extraction Optimization**:
   - Parallel fetching of URLs (with rate limiting)
   - Cache extracted content by URL
   - Skip extraction for low-credibility sources

3. **LLM Call Optimization**:
   - Batch multiple extractions in single Gemini call when possible
   - Use smaller context windows
   - Cache structured extractions

### Latency Expectations

- Query understanding: 2-3 seconds
- Search execution: 10-15 seconds (5-10 API calls)
- Content extraction: 20-30 seconds (fetching + parsing + LLM)
- Intelligence analysis: 5-10 seconds
- Report generation: 5-10 seconds (LLM call)
- Fact-checking: 5-10 seconds (LLM call)
- Email delivery: 2-3 seconds

**Total end-to-end**: 50-80 seconds per query

## Security Considerations

### API Key Management

- Store all API keys in `.env` file (never commit to version control)
- Use environment variables for all sensitive configuration
- Rotate API keys regularly
- Use separate keys for development and production

### Email Security

- Use SendGrid API keys (store securely in .env)
- Verify sender email address in SendGrid dashboard
- Validate recipient email addresses
- Sanitize report content before sending
- Monitor SendGrid delivery metrics and bounce rates

### Content Security

- Validate and sanitize all URLs before fetching
- Set timeouts on HTTP requests (30 seconds)
- Limit response size (10MB max)
- Handle malicious HTML safely (use BeautifulSoup with parser limits)

### Data Privacy

- Do not log sensitive information (API keys, email passwords)
- Sanitize logs before storage
- Do not persist user queries beyond session
- Clear state after workflow completion

## Deployment

### Local Development Setup

1. Install Python 3.10+
2. Create virtual environment: `python -m venv venv`
3. Activate: `source venv/bin/activate` (Unix) or `venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Configure `.env` file with API keys
6. Run: `python main.py`

### Production Considerations

- Use process manager (systemd, supervisor) for daemon mode
- Implement request queuing for rate limit management
- Add monitoring and alerting for API failures
- Set up log rotation and archival
- Consider containerization (Docker) for deployment
- Implement health check endpoint

## Future Enhancements

1. **Web Interface**: Replace terminal with web UI for query submission and report viewing
2. **Report Storage**: Persist reports to database for historical analysis
3. **Scheduled Queries**: Support recurring queries (daily regulatory updates)
4. **Multi-User Support**: User accounts and personalized alerts
5. **Advanced Analytics**: Trend analysis across multiple reports
6. **Custom Source Lists**: Allow users to configure trusted sources
7. **Export Formats**: Support PDF, Word, and JSON export
8. **Slack/Teams Integration**: Deliver reports via messaging platforms
9. **API Endpoint**: Expose workflow as REST API for programmatic access
10. **Caching Layer**: Redis cache for search results and extractions
