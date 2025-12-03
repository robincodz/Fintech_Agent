"""
Search Strategy Agent

This agent generates multiple targeted search queries from a structured query object.
It creates jurisdiction-specific variants for regulatory topics and ensures comprehensive
coverage across different search angles while maintaining uniqueness.

Requirements: 2.1, 2.2, 2.3, 2.4, 2.5
"""

from typing import List, Set
from config.fintech_config import (
    JURISDICTION_BODIES,
    MIN_SEARCH_QUERIES,
    MAX_SEARCH_QUERIES
)
from workflow import FintechAgentState


def search_strategy_agent(state: FintechAgentState) -> FintechAgentState:
    """
    Generate targeted search queries from structured query.
    
    This agent takes a structured query and generates 2-5 unique search queries
    that provide comprehensive coverage. For regulatory/ai_ml categories, it creates
    jurisdiction-specific queries targeting official regulatory bodies.
    
    Args:
        state: Current workflow state containing structured_query, category, and jurisdictions
        
    Returns:
        Updated state with search_queries list populated
        
    Requirements:
        - 2.1: Generate between 2-5 search queries
        - 2.2: Create jurisdiction-specific queries for identified jurisdictions
        - 2.3: Include queries targeting official regulatory bodies for regulatory/ai_ml
        - 2.4: Include base query with topic and time range
        - 2.5: Ensure all queries are unique
    """
    structured_query = state.get('structured_query', {})
    category = state.get('category', 'regulatory')
    jurisdictions = state.get('jurisdictions', [])
    
    # Extract query components
    topic = structured_query.get('topic', '')
    time_range = structured_query.get('time_range', '')
    keywords = structured_query.get('keywords', [])
    
    if not topic:
        # Fallback to original query if topic is missing
        topic = structured_query.get('original_query', state.get('query', ''))
    
    # Use a set to ensure uniqueness
    queries: Set[str] = set()
    
    # 1. Base query with topic and time range (Requirement 2.4)
    base_query = _build_base_query(topic, time_range)
    if base_query:
        queries.add(base_query)
    
    # 2. Add regulatory-focused variant for regulatory/ai_ml categories (Requirement 2.3)
    if category in ['regulatory', 'ai_ml']:
        regulatory_query = _build_regulatory_query(topic, time_range)
        if regulatory_query:
            queries.add(regulatory_query)
    
    # 3. Add jurisdiction-specific queries (Requirement 2.2)
    for jurisdiction in jurisdictions:
        jurisdiction_query = _build_jurisdiction_query(topic, jurisdiction, time_range)
        if jurisdiction_query:
            queries.add(jurisdiction_query)
    
    # 4. Add keyword-enhanced queries
    if keywords:
        keyword_query = _build_keyword_query(topic, keywords, time_range)
        if keyword_query:
            queries.add(keyword_query)
    
    # 5. Add category-specific query
    category_query = _build_category_query(topic, category, time_range)
    if category_query:
        queries.add(category_query)
    
    # Convert set to list and ensure we have the right number of queries (Requirement 2.1)
    query_list = list(queries)
    
    # Ensure we have at least MIN_SEARCH_QUERIES (2)
    if len(query_list) < MIN_SEARCH_QUERIES:
        # Add more generic variations if needed
        additional_queries = _generate_additional_queries(topic, time_range, MIN_SEARCH_QUERIES - len(query_list))
        for q in additional_queries:
            if q not in query_list:
                query_list.append(q)
                if len(query_list) >= MIN_SEARCH_QUERIES:
                    break
    
    # Limit to MAX_SEARCH_QUERIES (5)
    query_list = query_list[:MAX_SEARCH_QUERIES]
    
    # Update state with search queries (Requirement 2.5 - all queries are unique due to set usage)
    state['search_queries'] = query_list
    
    return state


def _build_base_query(topic: str, time_range: str) -> str:
    """
    Build the base search query combining topic and time range.
    
    Args:
        topic: Main subject of the query
        time_range: Time period for the search
        
    Returns:
        Base search query string
        
    Requirements: 2.4
    """
    if not topic:
        return ""
    
    query_parts = [topic]
    
    if time_range and time_range.lower() not in ['', 'any', 'all']:
        query_parts.append(time_range)
    
    return " ".join(query_parts).strip()


def _build_regulatory_query(topic: str, time_range: str) -> str:
    """
    Build a regulatory-focused search query.
    
    Args:
        topic: Main subject of the query
        time_range: Time period for the search
        
    Returns:
        Regulatory-focused search query string
        
    Requirements: 2.3
    """
    if not topic:
        return ""
    
    query_parts = [topic, "regulatory updates"]
    
    if time_range and time_range.lower() not in ['', 'any', 'all']:
        query_parts.append(time_range)
    
    return " ".join(query_parts).strip()


def _build_jurisdiction_query(topic: str, jurisdiction: str, time_range: str) -> str:
    """
    Build a jurisdiction-specific search query targeting regulatory bodies.
    
    Args:
        topic: Main subject of the query
        jurisdiction: Geographic jurisdiction (US, EU, UK, etc.)
        time_range: Time period for the search
        
    Returns:
        Jurisdiction-specific search query string
        
    Requirements: 2.2, 2.3
    """
    if not topic or not jurisdiction:
        return ""
    
    # Get the regulatory body for this jurisdiction
    regulatory_body = JURISDICTION_BODIES.get(jurisdiction, jurisdiction)
    
    query_parts = [regulatory_body, topic]
    
    if time_range and time_range.lower() not in ['', 'any', 'all']:
        query_parts.append(time_range)
    
    return " ".join(query_parts).strip()


def _build_keyword_query(topic: str, keywords: List[str], time_range: str) -> str:
    """
    Build a keyword-enhanced search query.
    
    Args:
        topic: Main subject of the query
        keywords: List of key terms
        time_range: Time period for the search
        
    Returns:
        Keyword-enhanced search query string
    """
    if not topic or not keywords:
        return ""
    
    # Filter out keywords that are already in the topic to avoid redundancy
    topic_lower = topic.lower()
    filtered_keywords = [kw for kw in keywords if kw.lower() not in topic_lower]
    
    if not filtered_keywords:
        return ""
    
    # Use the first few unique keywords to enhance the query
    key_terms = " ".join(filtered_keywords[:2])
    
    query_parts = [topic, key_terms]
    
    if time_range and time_range.lower() not in ['', 'any', 'all']:
        query_parts.append(time_range)
    
    return " ".join(query_parts).strip()


def _build_category_query(topic: str, category: str, time_range: str) -> str:
    """
    Build a category-specific search query.
    
    Args:
        topic: Main subject of the query
        category: Query category (regulatory, crypto_blockchain, etc.)
        time_range: Time period for the search
        
    Returns:
        Category-specific search query string
    """
    if not topic:
        return ""
    
    # Map categories to search terms
    category_terms = {
        'regulatory': 'compliance regulations',
        'crypto_blockchain': 'cryptocurrency blockchain',
        'ai_ml': 'artificial intelligence machine learning',
        'banking': 'banking financial services',
        'markets': 'financial markets',
        'legal': 'legal framework'
    }
    
    category_term = category_terms.get(category, category)
    
    query_parts = [topic, category_term]
    
    if time_range and time_range.lower() not in ['', 'any', 'all']:
        query_parts.append(time_range)
    
    return " ".join(query_parts).strip()


def _generate_additional_queries(topic: str, time_range: str, count: int) -> List[str]:
    """
    Generate additional generic query variations to meet minimum count.
    
    Args:
        topic: Main subject of the query
        time_range: Time period for the search
        count: Number of additional queries needed
        
    Returns:
        List of additional search query strings
    """
    if not topic:
        return []
    
    additional = []
    
    # Variation 1: Topic + "news"
    if count > 0:
        query = f"{topic} news"
        if time_range and time_range.lower() not in ['', 'any', 'all']:
            query += f" {time_range}"
        additional.append(query.strip())
    
    # Variation 2: Topic + "updates"
    if count > 1:
        query = f"{topic} updates"
        if time_range and time_range.lower() not in ['', 'any', 'all']:
            query += f" {time_range}"
        additional.append(query.strip())
    
    # Variation 3: Topic + "announcement"
    if count > 2:
        query = f"{topic} announcement"
        if time_range and time_range.lower() not in ['', 'any', 'all']:
            query += f" {time_range}"
        additional.append(query.strip())
    
    return additional[:count]
