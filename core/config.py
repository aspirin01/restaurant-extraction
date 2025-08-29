"""Configuration for the restaurant extraction pipeline."""
import os
from typing import Dict, List, Optional

class Config:
    """Central configuration for the extraction pipeline."""
    
    # Agent model configurations
    SLM_MODEL_PATH = os.environ.get("SLM_MODEL_PATH", "models/slm/model")
    LLM_MODEL_PATH = os.environ.get("LLM_MODEL_PATH", "models/llm/model")
    
    # Processing limits
    MAX_CONCURRENT_EXTRACTIONS = int(os.environ.get("MAX_CONCURRENT_EXTRACTIONS", "10"))
    MAX_RETRIES = int(os.environ.get("MAX_RETRIES", "3"))
    RETRY_DELAY_SECONDS = int(os.environ.get("RETRY_DELAY_SECONDS", "5"))
    
    # Storage configuration
    DOCUMENT_STORE_URI = os.environ.get("DOCUMENT_STORE_URI", "mongodb://localhost:27017/restaurant_docs")
    STRUCTURED_DB_URI = os.environ.get("STRUCTURED_DB_URI", "postgresql://user:password@localhost/restaurant_data")
    METADATA_REPO_URI = os.environ.get("METADATA_REPO_URI", "redis://localhost:6379/0")
    
    # Validation thresholds
    MIN_CONFIDENCE_THRESHOLD = float(os.environ.get("MIN_CONFIDENCE_THRESHOLD", "0.7"))
    MIN_COMPLETENESS_THRESHOLD = float(os.environ.get("MIN_COMPLETENESS_THRESHOLD", "0.6"))
    
    # Source discovery configuration
    KNOWN_SOURCES = [
        "zomato.com",
        "swiggy.com",
        "dineout.co.in",
        "eazydiner.com",
        "magicpin.in",
        "tripadvisor.in",
        "foodpanda.in",
        "nearbuy.com",
        "data.gov.in/restaurants",
    ]
    
    # Logging configuration
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
    ENABLE_TELEMETRY = os.environ.get("ENABLE_TELEMETRY", "true").lower() == "true"