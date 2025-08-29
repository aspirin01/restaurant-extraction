"""Test fixtures for the restaurant extraction pipeline."""

import os
import pytest
import asyncio
from unittest.mock import MagicMock, patch

@pytest.fixture
def mock_config():
    """Mock configuration for tests."""
    with patch("core.config.Config") as mock_config:
        # Set default test values
        mock_config.SLM_MODEL_PATH = "test_models/slm/model"
        mock_config.LLM_MODEL_PATH = "test_models/llm/model"
        mock_config.MAX_CONCURRENT_EXTRACTIONS = 5
        mock_config.MAX_RETRIES = 2
        mock_config.RETRY_DELAY_SECONDS = 1
        mock_config.DOCUMENT_STORE_URI = "memory://test_document_store"
        mock_config.STRUCTURED_DB_URI = "memory://test_structured_db"
        mock_config.METADATA_REPO_URI = "memory://test_metadata_repo"
        mock_config.MIN_CONFIDENCE_THRESHOLD = 0.6
        mock_config.MIN_COMPLETENESS_THRESHOLD = 0.5
        mock_config.KNOWN_SOURCES = ["test.com", "example.com"]
        mock_config.LOG_LEVEL = "INFO"
        mock_config.ENABLE_TELEMETRY = False
        
        yield mock_config

@pytest.fixture
def mock_source_discovery_agent():
    """Mock source discovery agent."""
    mock_agent = MagicMock()
    mock_agent.process.return_value = [
        {
            "source_id": "src_1234",
            "source_name": "test.com",
            "source_type": "website",
            "source_url": "https://test.com",
            "confidence": 0.9,
            "priority": 0.8
        },
        {
            "source_id": "src_5678",
            "source_name": "example.com",
            "source_type": "platform",
            "source_url": "https://example.com",
            "confidence": 0.85,
            "priority": 0.75
        }
    ]
    
    return mock_agent

@pytest.fixture
def mock_crawler_agent():
    """Mock crawler agent."""
    mock_agent = MagicMock()
    
    async def mock_process(sources):
        return [
            {
                **sources[0],
                "raw_content": "<html><body><h1>Test Restaurant</h1></body></html>",
                "crawl_success": True
            },
            {
                **sources[1],
                "raw_content": {"restaurants": [{"name": "Example Restaurant", "rating": 4.5}]},
                "crawl_success": True
            }
        ]
    
    mock_agent.process = mock_process
    return mock_agent

@pytest.fixture
def mock_content_classifier_agent():
    """Mock content classifier agent."""
    mock_agent = MagicMock()
    
    def mock_process(sources):
        return [
            {
                **sources[0],
                "classified_content": {
                    "menu_content": sources[0]["raw_content"],
                    "contact_content": sources[0]["raw_content"],
                    "location_content": sources[0]["raw_content"],
                    "hours_content": sources[0]["raw_content"],
                    "reviews_content": None
                },
                "classification_success": True
            },
            {
                **sources[1],
                "classified_content": {
                    "menu_content": sources[1]["raw_content"]["restaurants"][0],
                    "contact_content": sources[1]["raw_content"]["restaurants"][0],
                    "location_content": sources[1]["raw_content"]["restaurants"][0],
                    "hours_content": sources[1]["raw_content"]["restaurants"][0],
                    "reviews_content": sources[1]["raw_content"]["restaurants"][0]
                },
                "classification_success": True
            }
        ]
    
    mock_agent.process = mock_process
    return mock_agent

@pytest.fixture
def mock_extraction_agents():
    """Mock extraction agents."""
    mock_menu_agent = MagicMock()
    mock_contact_agent = MagicMock()
    mock_location_agent = MagicMock()
    mock_hours_agent = MagicMock()
    mock_reviews_agent = MagicMock()
    
    # Set up mock returns for each agent
    mock_menu_agent.process.return_value = {
        "last_updated": "2023-07-15T12:00:00Z",
        "categories": [
            {
                "name": "Appetizers",
                "items": [
                    {
                        "name": "Test Appetizer",
                        "price": 100.0,
                        "currency": "INR",
                        "sources": ["src_1234"],
                        "confidence": 0.9
                    }
                ]
            }
        ],
        "sources": ["src_1234"],
        "confidence": 0.85
    }
    
    mock_contact_agent.process.return_value = {
        "phone_numbers": [
            {
                "value": "+91 9876543210",
                "type": "primary",
                "sources": ["src_1234"],
                "confidence": 0.95
            }
        ],
        "email": {
            "value": "test@example.com",
            "sources": ["src_1234"],
            "confidence": 0.9
        },
        "website": {
            "value": "https://test.com",
            "sources": ["src_1234"],
            "confidence": 0.95
        },
        "social_media": []
    }
    
    mock_location_agent.process.return_value = {
        "address": {
            "full_address": "123 Test Street, Test City, Test State 12345, India",
            "street": "123 Test Street",
            "city": "Test City",
            "state": "Test State",
            "postal_code": "12345",
            "country": "India",
            "sources": ["src_1234"],
            "confidence": 0.9
        },
        "geo_coordinates": {
            "latitude": 12.9716,
            "longitude": 77.5946,
            "sources": ["src_1234"],
            "confidence": 0.85
        },
        "multiple_outlets": False,
        "region": "Test Region"
    }
    
    mock_hours_agent.process.return_value = [
        {
            "day": "monday",
            "open_time": "09:00",
            "close_time": "21:00",
            "is_closed": False,
            "special_hours": False,
            "sources": ["src_1234"],
            "confidence": 0.9
        },
        {
            "day": "tuesday",
            "open_time": "09:00",
            "close_time": "21:00",
            "is_closed": False,
            "special_hours": False,
            "sources": ["src_1234"],
            "confidence": 0.9
        }
    ]
    
    mock_reviews_agent.process.return_value = {
        "aggregate_rating": {
            "value": 4.2,
            "count": 10,
            "sources": ["src_1234"],
            "confidence": 0.9
        },
        "ratings_breakdown": {
            "food": 4.3,
            "service": 4.1,
            "sources": ["src_1234"],
            "confidence": 0.85
        },
        "reviews": [
            {
                "text": "Great food!",
                "rating": 5.0,
                "author": "Test User",
                "date": "2023-06-15T18:30:00Z",
                "source": "src_1234",
                "confidence": 0.95
            }
        ]
    }
    
    return {
        "menu": mock_menu_agent,
        "contact": mock_contact_agent,
        "location": mock_location_agent,
        "hours": mock_hours_agent,
        "reviews": mock_reviews_agent
    }

@pytest.fixture
def mock_validation_agents():
    """Mock validation agents."""
    mock_schema_validator = MagicMock()
    mock_consistency_checker = MagicMock()
    mock_completeness_evaluator = MagicMock()
    mock_synthesis_agent = MagicMock()
    
    # Set up mock returns for each agent
    mock_schema_validator.process.return_value = (
        True,  # is_valid
        {"restaurant_id": "test_id", "metadata": {"version": 1}},  # validated_data
        []  # validation_issues
    )
    
    mock_consistency_checker.process.return_value = (
        {"restaurant_id": "test_id", "metadata": {"version": 1}},  # updated_data
        []  # consistency_issues
    )
    
    mock_completeness_evaluator.process.return_value = (
        {"restaurant_id": "test_id", "metadata": {"version": 1, "completeness_score": 0.8}},  # updated_data
        {"overall_score": 0.8, "required_score": 0.9, "recommended_score": 0.7}  # completeness_report
    )
    
    mock_synthesis_agent.process.return_value = {
        "restaurant_id": "test_id", 
        "metadata": {"version": 1, "completeness_score": 0.85, "confidence_score": 0.9}
    }
    
    return {
        "schema_validator": mock_schema_validator,
        "consistency_checker": mock_consistency_checker,
        "completeness_evaluator": mock_completeness_evaluator,
        "synthesis_agent": mock_synthesis_agent
    }

@pytest.fixture
def mock_storage():
    """Mock storage components."""
    mock_document_store = MagicMock()
    mock_structured_db = MagicMock()
    
    # Set up mock methods
    async def mock_store_sources(sources):
        return True
        
    async def mock_store_raw_content(source_id, content):
        return True
        
    async def mock_store_validation_issues(restaurant_id, issues):
        return True
        
    async def mock_store_restaurant(restaurant_data):
        return True
    
    mock_document_store.store_sources = mock_store_sources
    mock_document_store.store_raw_content = mock_store_raw_content
    mock_document_store.store_validation_issues = mock_store_validation_issues
    mock_structured_db.store_restaurant = mock_store_restaurant
    
    return {
        "document_store": mock_document_store,
        "structured_db": mock_structured_db
    }

@pytest.fixture
def event_loop():
    """Create an instance of the default event loop for each test."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()
