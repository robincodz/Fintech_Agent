"""
Configuration Module

This module provides centralized configuration management for the Fintech Intelligence Agent,
including environment variable loading, category definitions, source credibility tiers,
and prompt templates.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Import configuration constants
from config.fintech_config import (
    FINTECH_CATEGORIES,
    TRUSTED_SOURCES,
    JURISDICTION_BODIES,
    JURISDICTIONS,
    CREDIBILITY_SCORES,
    ALERT_SEVERITY_LEVELS,
    ALERT_TYPES,
    CONFIDENCE_THRESHOLD_HUMAN_REVIEW,
    MIN_TIER1_SOURCES_REGULATORY,
    MAX_RETRIES,
    BACKOFF_FACTOR,
    MIN_SEARCH_QUERIES,
    MAX_SEARCH_QUERIES,
    RESULTS_PER_QUERY
)

# Import prompt templates
from config.prompts import (
    QUERY_UNDERSTANDING_PROMPT,
    CONTENT_EXTRACTION_PROMPT,
    INTELLIGENCE_ANALYSIS_PROMPT,
    REPORT_GENERATION_PROMPT,
    FACT_CHECKING_PROMPT,
    SEARCH_REFINEMENT_PROMPT
)

# Environment Variables
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GOOGLE_SEARCH_API_KEY = os.getenv("GOOGLE_SEARCH_API_KEY")
GOOGLE_SEARCH_ENGINE_ID = os.getenv("GOOGLE_SEARCH_ENGINE_ID")
SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")
SENDGRID_FROM_EMAIL = os.getenv("SENDGRID_FROM_EMAIL")
SENDGRID_FROM_NAME = os.getenv("SENDGRID_FROM_NAME", "Fintech Intelligence Agent")
RECIPIENT_EMAIL = os.getenv("RECIPIENT_EMAIL")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Validation function for required environment variables
def validate_environment():
    """
    Validate that all required environment variables are set.
    
    Raises:
        ValueError: If any required environment variable is missing
    """
    required_vars = {
        "GOOGLE_API_KEY": GOOGLE_API_KEY,
        "GOOGLE_SEARCH_API_KEY": GOOGLE_SEARCH_API_KEY,
        "GOOGLE_SEARCH_ENGINE_ID": GOOGLE_SEARCH_ENGINE_ID,
        "SENDGRID_API_KEY": SENDGRID_API_KEY,
        "SENDGRID_FROM_EMAIL": SENDGRID_FROM_EMAIL,
        "RECIPIENT_EMAIL": RECIPIENT_EMAIL
    }
    
    missing_vars = [var_name for var_name, var_value in required_vars.items() if not var_value]
    
    if missing_vars:
        raise ValueError(
            f"Missing required environment variables: {', '.join(missing_vars)}\n"
            f"Please ensure your .env file is properly configured."
        )

# Helper function to get credibility score for a domain
def get_credibility_score(domain: str) -> int:
    """
    Get the credibility score for a given domain.
    
    Args:
        domain: The domain name to check (e.g., 'sec.gov')
    
    Returns:
        int: Credibility score (10 for tier_1, 7 for tier_2, 5 for tier_3, 1 for other)
    """
    domain_lower = domain.lower()
    
    if domain_lower in TRUSTED_SOURCES["tier_1"]:
        return CREDIBILITY_SCORES["tier_1"]
    elif domain_lower in TRUSTED_SOURCES["tier_2"]:
        return CREDIBILITY_SCORES["tier_2"]
    elif domain_lower in TRUSTED_SOURCES["tier_3"]:
        return CREDIBILITY_SCORES["tier_3"]
    else:
        return CREDIBILITY_SCORES["other"]

# Helper function to get tier name for a domain
def get_source_tier(domain: str) -> str:
    """
    Get the tier name for a given domain.
    
    Args:
        domain: The domain name to check (e.g., 'sec.gov')
    
    Returns:
        str: Tier name ('Tier-1', 'Tier-2', 'Tier-3', or 'Other')
    """
    domain_lower = domain.lower()
    
    if domain_lower in TRUSTED_SOURCES["tier_1"]:
        return "Tier-1"
    elif domain_lower in TRUSTED_SOURCES["tier_2"]:
        return "Tier-2"
    elif domain_lower in TRUSTED_SOURCES["tier_3"]:
        return "Tier-3"
    else:
        return "Other"

__all__ = [
    # Configuration constants
    "FINTECH_CATEGORIES",
    "TRUSTED_SOURCES",
    "JURISDICTION_BODIES",
    "JURISDICTIONS",
    "CREDIBILITY_SCORES",
    "ALERT_SEVERITY_LEVELS",
    "ALERT_TYPES",
    "CONFIDENCE_THRESHOLD_HUMAN_REVIEW",
    "MIN_TIER1_SOURCES_REGULATORY",
    "MAX_RETRIES",
    "BACKOFF_FACTOR",
    "MIN_SEARCH_QUERIES",
    "MAX_SEARCH_QUERIES",
    "RESULTS_PER_QUERY",
    
    # Prompt templates
    "QUERY_UNDERSTANDING_PROMPT",
    "CONTENT_EXTRACTION_PROMPT",
    "INTELLIGENCE_ANALYSIS_PROMPT",
    "REPORT_GENERATION_PROMPT",
    "FACT_CHECKING_PROMPT",
    "SEARCH_REFINEMENT_PROMPT",
    
    # Environment variables
    "GOOGLE_API_KEY",
    "GOOGLE_SEARCH_API_KEY",
    "GOOGLE_SEARCH_ENGINE_ID",
    "SENDGRID_API_KEY",
    "SENDGRID_FROM_EMAIL",
    "SENDGRID_FROM_NAME",
    "RECIPIENT_EMAIL",
    "LOG_LEVEL",
    
    # Helper functions
    "validate_environment",
    "get_credibility_score",
    "get_source_tier"
]
