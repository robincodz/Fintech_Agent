"""
Fintech Intelligence Agent Configuration

This module contains all configuration constants for the fintech intelligence system,
including category definitions, trusted source tiers, jurisdiction mappings, and
regulatory body information.
"""

# Fintech Categories
FINTECH_CATEGORIES = [
    "regulatory",
    "crypto_blockchain",
    "ai_ml",
    "banking",
    "markets",
    "legal"
]

# Trusted Sources organized by credibility tier
TRUSTED_SOURCES = {
    "tier_1": [
        # US Regulatory Bodies
        "sec.gov",
        "federalreserve.gov",
        "fdic.gov",
        "occ.gov",
        "cftc.gov",
        "finra.org",
        
        # UK Regulatory Bodies
        "fca.org.uk",
        "bankofengland.co.uk",
        
        # EU Regulatory Bodies
        "eba.europa.eu",
        "esma.europa.eu",
        "ecb.europa.eu",
        "europa.eu",
        
        # Asia-Pacific Regulatory Bodies
        "mas.gov.sg",
        "hkma.gov.hk",
        "fsa.go.jp",
        "apra.gov.au",
        "asic.gov.au"
    ],
    "tier_2": [
        # Major Financial News Outlets
        "bloomberg.com",
        "reuters.com",
        "wsj.com",
        "ft.com",
        "cnbc.com",
        "marketwatch.com",
        
        # Crypto/Blockchain News
        "coindesk.com",
        "theblockcrypto.com",
        "cointelegraph.com"
    ],
    "tier_3": [
        # Professional Analysis and Legal Firms
        "lexology.com",
        "jdsupra.com",
        "pwc.com",
        "deloitte.com",
        "ey.com",
        "kpmg.com",
        "bakermckenzie.com",
        "dlapiper.com",
        "skadden.com"
    ]
}

# Jurisdiction to Regulatory Body Mapping
JURISDICTION_BODIES = {
    "US": "SEC (Securities and Exchange Commission)",
    "EU": "EBA (European Banking Authority) / ESMA (European Securities and Markets Authority)",
    "UK": "FCA (Financial Conduct Authority)",
    "Singapore": "MAS (Monetary Authority of Singapore)",
    "Hong Kong": "HKMA (Hong Kong Monetary Authority)",
    "Japan": "FSA (Financial Services Agency)",
    "Australia": "APRA (Australian Prudential Regulation Authority) / ASIC (Australian Securities and Investments Commission)"
}

# Valid Jurisdictions
JURISDICTIONS = [
    "US",
    "EU",
    "UK",
    "Singapore",
    "Hong Kong",
    "Japan",
    "Australia"
]

# Credibility Score Mapping
CREDIBILITY_SCORES = {
    "tier_1": 10,
    "tier_2": 7,
    "tier_3": 5,
    "other": 1
}

# Alert Severity Levels
ALERT_SEVERITY_LEVELS = ["high", "medium", "low"]

# Alert Types
ALERT_TYPES = [
    "compliance_deadline",
    "enforcement_action",
    "breaking_change"
]

# Confidence Score Thresholds
CONFIDENCE_THRESHOLD_HUMAN_REVIEW = 0.7
MIN_TIER1_SOURCES_REGULATORY = 2

# API Retry Configuration
MAX_RETRIES = 3
BACKOFF_FACTOR = 2

# Search Configuration
MIN_SEARCH_QUERIES = 2
MAX_SEARCH_QUERIES = 5
RESULTS_PER_QUERY = 10
