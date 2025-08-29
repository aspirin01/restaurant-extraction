"""Schema definitions for the restaurant extraction pipeline."""

from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field, HttpUrl, validator
from datetime import datetime
from enum import Enum

class SourceType(str, Enum):
    """Types of data sources."""
    
    WEBSITE = "website"
    PLATFORM = "platform"
    DATASET = "dataset"
    DOCUMENT = "document"

class PriceRange(str, Enum):
    """Price range categories."""
    
    BUDGET = "budget"
    MID_RANGE = "mid-range"
    PREMIUM = "premium"
    LUXURY = "luxury"

class PhoneType(str, Enum):
    """Types of phone numbers."""
    
    PRIMARY = "primary"
    SECONDARY = "secondary"
    RESERVATION = "reservation"
    DELIVERY = "delivery"

class Day(str, Enum):
    """Days of the week."""
    
    MONDAY = "monday"
    TUESDAY = "tuesday"
    WEDNESDAY = "wednesday"
    THURSDAY = "thursday"
    FRIDAY = "friday"
    SATURDAY = "saturday"
    SUNDAY = "sunday"

class SourcedValue(BaseModel):
    """A value with source tracking and confidence score."""
    
    value: Any
    sources: List[str] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)

class SourceInfo(BaseModel):
    """Information about a data source."""
    
    source_id: str
    source_type: SourceType
    source_url: Optional[HttpUrl]
    extraction_date: datetime
    reliability_score: float = Field(ge=0.0, le=1.0)

class ExtractionMetadata(BaseModel):
    """Metadata about the extraction process."""
    
    extraction_pipeline_version: str
    extraction_duration_ms: int
    agent_versions: Dict[str, str]

class RestaurantSchema(BaseModel):
    """Complete schema for restaurant data."""
    
    restaurant_id: str
    metadata: Dict[str, Any]
    basic_info: Dict[str, Any]
    contact_info: Dict[str, Any]
    location: Dict[str, Any]
    operating_hours: List[Dict[str, Any]]
    menu: Dict[str, Any]
    ratings_and_reviews: Dict[str, Any]
    facilities_and_services: Dict[str, Any]
    source_tracking: Dict[str, Any]