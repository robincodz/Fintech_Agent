# Implementation Plan

- [x] 1. Create Python virtual environment





  - Create virtual environment using `python -m venv venv`
  - Create activation instructions in README for Windows (venv\Scripts\activate) and Unix (source venv/bin/activate)
  - _Requirements: 11.1_

- [x] 2. Set up project structure and dependencies





  - Create directory structure: agents/, config/, utils/, tests/
  - Create requirements.txt with all dependencies (langgraph, langchain-google-genai, google-api-python-client, beautifulsoup4, newspaper3k, requests, python-dotenv, hypothesis)
  - Create .env.example template file
  - Create .gitignore to exclude .env and virtual environment
  - _Requirements: 11.1, 12.1_

- [x] 3. Implement configuration management






  - Create config/fintech_config.py with FINTECH_CATEGORIES, TRUSTED_SOURCES, JURISDICTION_BODIES, and JURISDICTIONS
  - Create config/prompts.py with all Gemini prompt templates
  - Create config/__init__.py
  - Load environment variables from .env file
  - _Requirements: 1.2, 1.3, 4.2, 4.3, 4.4, 4.5_

- [x] 4. Implement state management





  - Create workflow.py with FintechAgentState TypedDict definition
  - Include all required state fields: query, structured_query, category, jurisdictions, search_queries, raw_search_results, prioritized_results, extracted_intel, critical_alerts, action_items, report, verified_report, confidence_score, issues_found, needs_human_review, email_sent, errors, retry_count
  - _Requirements: 12.1, 12.4_

- [ ]* 4.1 Write property test for state initialization
  - **Property 33: State initialization completeness**
  - **Validates: Requirements 12.1**

- [x] 5. Implement Query Understanding Agent






  - Create agents/query_understanding.py
  - Implement query_understanding_agent function that calls Gemini API
  - Parse query to extract intent, topic, category, time_range, quantity, jurisdictions, keywords
  - Update state with structured_query, category, and jurisdictions
  - Handle Gemini API errors with retry logic
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5_

- [ ]* 5.1 Write property test for query parsing completeness
  - **Property 1: Query parsing completeness**
  - **Validates: Requirements 1.1, 1.4**

- [ ]* 5.2 Write property test for category classification
  - **Property 2: Category classification validity**
  - **Validates: Requirements 1.2**

- [ ]* 5.3 Write property test for jurisdiction extraction
  - **Property 3: Jurisdiction extraction accuracy**
  - **Validates: Requirements 1.3**

- [ ]* 5.4 Write property test for API retry behavior
  - **Property 4: API retry behavior**
  - **Validates: Requirements 1.5, 10.2**

- [x] 6. Implement Search Strategy Agent





  - Create agents/search_strategy.py
  - Implement search_strategy_agent function
  - Generate 3-6 search queries from structured_query
  - Create jurisdiction-specific queries for regulatory/ai_ml categories
  - Include base query with topic and time range
  - Ensure all queries are unique
  - Update state with search_queries list
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_

- [ ]* 6.1 Write property test for search query count bounds
  - **Property 5: Search query count bounds**
  - **Validates: Requirements 2.1**

- [ ]* 6.2 Write property test for jurisdiction-specific queries
  - **Property 6: Jurisdiction-specific query generation**
  - **Validates: Requirements 2.2**

- [ ]* 6.3 Write property test for regulatory query targeting
  - **Property 7: Regulatory query targeting**
  - **Validates: Requirements 2.3**

- [ ]* 6.4 Write property test for search query uniqueness
  - **Property 8: Search query uniqueness**
  - **Validates: Requirements 2.5**

- [x] 7. Implement Search Execution Agent





  - Create utils/google_search.py with Custom Search API wrapper
  - Create agents/search_execution.py
  - Implement search_execution_agent function
  - Execute each search query using Custom Search API
  - Retrieve top 10 results per query with title, URL, snippet, publish_date, source_domain
  - Deduplicate results by URL
  - Handle API errors and rate limits gracefully
  - Update state with raw_search_results
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_

- [ ]* 7.1 Write property test for URL deduplication
  - **Property 9: URL deduplication**
  - **Validates: Requirements 3.3**

- [ ]* 7.2 Write property test for search result completeness
  - **Property 10: Search result completeness**
  - **Validates: Requirements 3.2, 3.5**

- [x] 8. Implement Source Prioritization Agent





  - Create agents/source_prioritization.py
  - Implement source_prioritization_agent function
  - Assign credibility scores based on source domain (Tier-1: 10, Tier-2: 7, Tier-3: 5, Other: 1)
  - Sort results by credibility score descending
  - Select top N results based on original query quantity
  - Update state with prioritized_results
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6_

- [ ]* 8.1 Write property test for credibility score assignment
  - **Property 11: Credibility score assignment**
  - **Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5**

- [ ]* 8.2 Write property test for credibility-based sorting
  - **Property 12: Credibility-based sorting**
  - **Validates: Requirements 4.6**

- [x] 9. Implement quality threshold check and conditional logic




  - Add should_search_more function to workflow.py
  - Check if category is regulatory/ai_ml and Tier-1 source count < 2
  - Return "search_more" if retry_count < 2, else "proceed_to_extraction"
  - _Requirements: 4.7_

- [ ]* 9.1 Write property test for quality threshold retry trigger
  - **Property 13: Quality threshold retry trigger**
  - **Validates: Requirements 4.7**

- [x] 10. Implement Content Extraction Agent





  - Create utils/content_fetcher.py with HTTP fetching and HTML parsing
  - Create agents/content_extraction.py
  - Implement content_extraction_agent function
  - Fetch full HTML content from each prioritized result URL
  - Extract article text using BeautifulSoup4/Newspaper3k
  - Call Gemini API to extract structured intelligence (regulatory_body, jurisdiction, effective_date, compliance_deadline, entities_affected, key_requirements, penalties, operational_changes, cost_implications, related_regulations)
  - Handle extraction failures gracefully and continue with remaining URLs
  - Update state with extracted_intel list
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_

- [ ]* 10.1 Write property test for extraction error resilience
  - **Property 14: Extraction error resilience**
  - **Validates: Requirements 5.4, 10.4**

- [ ]* 10.2 Write property test for extracted intelligence structure
  - **Property 15: Extracted intelligence structure**
  - **Validates: Requirements 5.3, 5.5**

- [x] 11. Implement Intelligence Analysis Agent





  - Create agents/intelligence_analysis.py
  - Implement intelligence_analysis_agent function
  - Identify time-sensitive information (deadlines, enforcement actions)
  - Create critical alerts with type, description, deadline, severity, source_urls
  - Extract compliance action items
  - Cross-reference and consolidate information from multiple sources
  - Update state with critical_alerts and action_items
  - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_

- [ ]* 11.1 Write property test for critical alert structure
  - **Property 16: Critical alert structure**
  - **Validates: Requirements 6.2**

- [ ]* 11.2 Write property test for information consolidation
  - **Property 17: Information consolidation**
  - **Validates: Requirements 6.4**

- [x] 12. Implement Report Generation Agent










  - Create agents/report_generation.py
  - Implement report_generation_agent function
  - Call Gemini API with report generation prompt
  - Generate executive summary (2-3 paragraphs)
  - Organize findings by jurisdiction
  - List critical alerts with deadlines and severity
  - Present action items as numbered list
  - Include all sources with URL, title, and credibility tier
  - Cite specific sources for all data and findings
  - Format report in markdown
  - Update state with report
  - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7, 7.8_

- [ ]* 12.1 Write property test for executive summary length
  - **Property 18: Executive summary length**
  - **Validates: Requirements 7.2**

- [ ]* 12.2 Write property test for jurisdiction-based organization
  - **Property 19: Jurisdiction-based organization**
  - **Validates: Requirements 7.3**

- [ ]* 12.3 Write property test for source citation completeness
  - **Property 20: Source citation completeness**
  - **Validates: Requirements 7.6, 7.7**

- [ ]* 12.4 Write property test for markdown format validity
  - **Property 21: Markdown format validity**
  - **Validates: Requirements 7.8**

- [ ] 13. Implement Fact-Checking Agent
  - Create agents/fact_checking.py
  - Implement fact_checking_agent function
  - Call Gemini API with verification prompt
  - Verify dates (effective dates, publication dates)
  - Confirm regulatory body names and jurisdictions against source content
  - Cross-reference facts across multiple sources
  - Flag conflicting information in issues_found
  - Flag unverified claims from single sources
  - Calculate confidence score (0-1) based on source quality and issues
  - Set needs_human_review to true if confidence < 0.7 OR critical_alerts present
  - Update state with verified_report, confidence_score, issues_found, needs_human_review
  - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5, 8.6, 8.7_

- [ ]* 13.1 Write property test for conflict detection
  - **Property 22: Conflict detection**
  - **Validates: Requirements 8.4**

- [ ]* 13.2 Write property test for single-source flagging
  - **Property 23: Single-source flagging**
  - **Validates: Requirements 8.5**

- [ ]* 13.3 Write property test for confidence score bounds
  - **Property 24: Confidence score bounds**
  - **Validates: Requirements 8.6**

- [ ]* 13.4 Write property test for human review trigger
  - **Property 25: Human review trigger**
  - **Validates: Requirements 8.7**

- [ ] 14. Implement Email Delivery Agent
  - Create utils/email_sender.py with SendGrid API wrapper
  - Create agents/email_delivery.py
  - Implement email_delivery_agent function
  - Format report for email (HTML and plain text)
  - Create subject line with category and current date
  - Include executive summary, critical alerts count, action items, full report text
  - Add footer with confidence score, source count, Tier-1 source count
  - Send email via SendGrid API
  - Handle delivery errors and log outcome
  - Set email_sent to true on success
  - Update state with email_sent
  - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6_

- [ ]* 14.1 Write property test for email format completeness
  - **Property 26: Email format completeness**
  - **Validates: Requirements 9.3, 9.4**

- [ ]* 14.2 Write property test for email subject format
  - **Property 27: Email subject format**
  - **Validates: Requirements 9.2**

- [ ]* 14.3 Write property test for delivery status tracking
  - **Property 28: Delivery status tracking**
  - **Validates: Requirements 9.6**

- [ ] 15. Implement error handling and logging
  - Create utils/__init__.py with error logging utilities
  - Implement log_error function that logs with timestamp and context
  - Implement retry_with_backoff function with exponential backoff
  - Add error handling to all agents
  - Ensure errors are logged and added to state['errors']
  - Implement retry limit enforcement (max 3 retries)
  - _Requirements: 10.1, 10.2, 10.3, 10.4, 10.5_

- [ ]* 15.1 Write property test for error logging completeness
  - **Property 29: Error logging completeness**
  - **Validates: Requirements 10.1**

- [ ]* 15.2 Write property test for retry limit enforcement
  - **Property 30: Retry limit enforcement**
  - **Validates: Requirements 10.3**

- [ ] 16. Implement LangGraph workflow orchestration
  - Complete workflow.py with LangGraph StateGraph setup
  - Add all agent nodes to workflow
  - Add edges connecting agents in sequence
  - Add conditional edge for should_search_more (source_prioritization -> search_strategy or content_extraction)
  - Add conditional edge for needs_human_review (fact_checking -> email_delivery)
  - Implement needs_human_review decision function
  - Set entry point to query_understanding
  - Set exit point after email_delivery
  - Compile workflow
  - _Requirements: 12.2, 12.3_

- [ ]* 16.1 Write property test for state persistence
  - **Property 34: State persistence**
  - **Validates: Requirements 12.4**

- [ ] 17. Implement terminal interface
  - Create main.py with terminal CLI
  - Display welcome message on startup
  - Prompt user for query input in loop
  - Display processing message when query submitted
  - Run LangGraph workflow with user query
  - Display confidence score and recipient email on completion
  - Display warning message if needs_human_review is true
  - Handle "quit" command to exit gracefully
  - _Requirements: 11.1, 11.2, 11.3, 11.4, 11.5_

- [ ]* 17.1 Write property test for workflow completion display
  - **Property 31: Workflow completion display**
  - **Validates: Requirements 11.3**

- [ ]* 17.2 Write property test for human review warning display
  - **Property 32: Human review warning display**
  - **Validates: Requirements 11.4**

- [ ] 18. Create test infrastructure
  - Create tests/__init__.py
  - Create tests/property_tests/__init__.py
  - Create tests/unit/__init__.py
  - Set up Hypothesis configuration (min 100 iterations)
  - Create custom generators for financial queries, search results, and intelligence data
  - Create pytest.ini configuration file
  - _Requirements: All testing requirements_

- [ ] 19. Create documentation
  - Create README.md with project overview, setup instructions, and usage examples
  - Document API key setup process (Gemini, Custom Search, Gmail)
  - Document configuration options in .env
  - Include example queries and expected outputs
  - Document rate limits and daily capacity
  - _Requirements: All requirements_

- [ ] 20. Final checkpoint - Ensure all tests pass
  - Run all property-based tests
  - Run all unit tests
  - Verify test coverage
  - Fix any failing tests
  - Ensure all tests pass, ask the user if questions arise
