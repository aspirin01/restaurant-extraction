"""Tests for the extraction agents."""

import pytest
from unittest.mock import patch, MagicMock

from agents.discovery.source_discovery_agent import SourceDiscoveryAgent
from agents.discovery.crawler_agent import CrawlerAgent
from agents.discovery.content_classifier_agent import ContentClassifierAgent
from agents.extraction.menu_extraction_agent import MenuExtractionAgent
from agents.extraction.contact_extraction_agent import ContactExtractionAgent
from agents.extraction.location_extraction_agent import LocationExtractionAgent
from agents.extraction.hours_extraction_agent import HoursExtractionAgent
from agents.extraction.reviews_extraction_agent import ReviewsExtractionAgent
from agents.validation.schema_validator import SchemaValidatorAgent
from agents.validation.consistency_checker_agent import ConsistencyCheckerAgent
from agents.validation.completeness_evaluator_agent import CompletenessEvaluatorAgent
from agents.validation.synthesis_agent import SynthesisAgent

def test_source_discovery_agent(mock_config):
    """Test the source discovery agent."""
    with patch("agents.discovery.source_discovery_agent.Config", mock_config):
        agent = SourceDiscoveryAgent()
        result = agent.process("test query")
        
        # Check that the result is a list of sources
        assert isinstance(result, list)
        assert len(result) > 0
        
        # Check that each source has the required fields
        for source in result:
            assert "source_id" in source
            assert "source_name" in source
            assert "source_type" in source
            assert "source_url" in source
            assert "confidence" in source
            assert "priority" in source

@pytest.mark.asyncio
async def test_crawler_agent():
    """Test the crawler agent."""
    agent = CrawlerAgent()
    
    # Create test sources
    sources = [
        {
            "source_id": "src_1234",
            "source_name": "test.com",
            "source_type": "website",
            "source_url": "https://test.com"
        },
        {
            "source_id": "src_5678",
            "source_name": "example.com",
            "source_type": "platform",
            "source_url": "https://example.com"
        }
    ]
    
    result = await agent.process(sources)
    
    # Check that the result is a list of sources with raw content
    assert isinstance(result, list)
    assert len(result) == len(sources)
    
    # Check that each source has the required fields
    for source in result:
        assert "source_id" in source
        assert "raw_content" in source
        assert "crawl_success" in source

def test_content_classifier_agent():
    """Test the content classifier agent."""
    agent = ContentClassifierAgent()
    
    # Create test sources
    sources = [
        {
            "source_id": "src_1234",
            "source_name": "test.com",
            "source_type": "website",
            "source_url": "https://test.com",
            "raw_content": "<html><body><h1>Test Restaurant</h1></body></html>",
            "crawl_success": True
        },
        {
            "source_id": "src_5678",
            "source_name": "example.com",
            "source_type": "platform",
            "source_url": "https://example.com",
            "raw_content": {"restaurants": [{"name": "Example Restaurant", "rating": 4.5}]},
            "crawl_success": True
        }
    ]
    
    result = agent.process(sources)
    
    # Check that the result is a list of sources with classified content
    assert isinstance(result, list)
    assert len(result) == len(sources)
    
    # Check that each source has the required fields
    for source in result:
        assert "source_id" in source
        assert "classified_content" in source
        assert "classification_success" in source
        
        # Check that classified content has the expected structure
        classified_content = source["classified_content"]
        assert "menu_content" in classified_content
        assert "contact_content" in classified_content
        assert "location_content" in classified_content
        assert "hours_content" in classified_content
        assert "reviews_content" in classified_content

def test_menu_extraction_agent():
    """Test the menu extraction agent."""
    agent = MenuExtractionAgent()
    
    # Create test source
    source = {
        "source_id": "src_1234",
        "raw_content": "<html><body><h1>Test Restaurant</h1></body></html>",
        "classified_content": {
            "menu_content": "<html><body><h1>Test Restaurant</h1></body></html>"
        }
    }
    
    result = agent.process(source)
    
    # Check that the result has the expected structure
    assert isinstance(result, dict)
    assert "last_updated" in result
    assert "categories" in result
    assert isinstance(result["categories"], list)
    assert "sources" in result
    assert "confidence" in result

def test_contact_extraction_agent():
    """Test the contact extraction agent."""
    agent = ContactExtractionAgent()
    
    # Create test source
    source = {
        "source_id": "src_1234",
        "classified_content": {
            "contact_content": "<html><body><h1>Test Restaurant</h1></body></html>"
        }
    }
    
    result = agent.process(source)
    
    # Check that the result has the expected structure
    assert isinstance(result, dict)
    assert "phone_numbers" in result
    assert "email" in result
    assert "website" in result
    assert "social_media" in result

def test_location_extraction_agent():
    """Test the location extraction agent."""
    agent = LocationExtractionAgent()
    
    # Create test source
    source = {
        "source_id": "src_1234",
        "classified_content": {
            "location_content": "<html><body><h1>Test Restaurant</h1></body></html>"
        }
    }
    
    result = agent.process(source)
    
    # Check that the result has the expected structure
    assert isinstance(result, dict)
    assert "address" in result
    assert "geo_coordinates" in result
    assert "multiple_outlets" in result
    assert "region" in result

def test_hours_extraction_agent():
    """Test the hours extraction agent."""
    agent = HoursExtractionAgent()
    
    # Create test source
    source = {
        "source_id": "src_1234",
        "classified_content": {
            "hours_content": "<html><body><h1>Test Restaurant</h1></body></html>"
        }
    }
    
    result = agent.process(source)
    
    # Check that the result has the expected structure
    assert isinstance(result, list)
    assert len(result) > 0
    
    # Check that each day has the required fields
    for day in result:
        assert "day" in day
        assert "open_time" in day
        assert "close_time" in day
        assert "is_closed" in day
        assert "sources" in day
        assert "confidence" in day

def test_reviews_extraction_agent():
    """Test the reviews extraction agent."""
    agent = ReviewsExtractionAgent()
    
    # Create test source
    source = {
        "source_id": "src_1234",
        "classified_content": {
            "reviews_content": "<html><body><h1>Test Restaurant</h1></body></html>"
        }
    }
    
    result = agent.process(source)
    
    # Check that the result has the expected structure
    assert isinstance(result, dict)
    assert "aggregate_rating" in result
    assert "ratings_breakdown" in result
    assert "reviews" in result
    
    # Check that aggregate rating has the required fields
    assert "value" in result["aggregate_rating"]
    assert "count" in result["aggregate_rating"]
    assert "sources" in result["aggregate_rating"]
    assert "confidence" in result["aggregate_rating"]

def test_schema_validator_agent():
    """Test the schema validator agent."""
    with patch("agents.validation.schema_validator.RestaurantSchema") as mock_schema:
        # Mock the schema validation
        mock_schema.return_value.dict.return_value = {"restaurant_id": "test_id"}
        
        agent = SchemaValidatorAgent()
        
        # Create test data
        restaurant_data = {
            "restaurant_id": "test_id",
            "basic_info": {
                "name": {
                    "value": "Test Restaurant",
                    "sources": ["src_1234"],
                    "confidence": 0.9
                }
            }
        }
        
        is_valid, validated_data, validation_issues = agent.process(restaurant_data)
        
        # Check that validation was successful
        assert is_valid is True
        assert validated_data == {"restaurant_id": "test_id"}
        assert isinstance(validation_issues, list)

def test_consistency_checker_agent():
    """Test the consistency checker agent."""
    agent = ConsistencyCheckerAgent()
    
    # Create test data
    restaurant_data = {
        "restaurant_id": "test_id",
        "basic_info": {
            "name": {
                "value": "Test Restaurant",
                "sources": ["src_1234", "src_5678"],
                "confidence": 0.9
            }
        },
        "location": {
            "address": {
                "full_address": "123 Test Street, Test City",
                "sources": ["src_1234", "src_5678"],
                "confidence": 0.9
            }
        }
    }
    
    updated_data, consistency_issues = agent.process(restaurant_data)
    
    # Check that consistency checking worked
    assert isinstance(updated_data, dict)
    assert isinstance(consistency_issues, list)
    assert len(consistency_issues) > 0  # We expect some consistency issues due to our mock data

def test_completeness_evaluator_agent():
    """Test the completeness evaluator agent."""
    agent = CompletenessEvaluatorAgent()
    
    # Create test data with some missing fields
    restaurant_data = {
        "restaurant_id": "test_id",
        "basic_info": {
            "name": {
                "value": "Test Restaurant",
                "sources": ["src_1234"],
                "confidence": 0.9
            }
        },
        "contact_info": {
            "phone_numbers": [
                {
                    "value": "+91 9876543210",
                    "type": "primary",
                    "sources": ["src_1234"],
                    "confidence": 0.95
                }
            ]
        }
        # Missing location, operating_hours, menu
    }
    
    updated_data, completeness_report = agent.process(restaurant_data)
    
    # Check that completeness evaluation worked
    assert isinstance(updated_data, dict)
    assert "metadata" in updated_data
    assert "completeness_score" in updated_data["metadata"]
    
    assert isinstance(completeness_report, dict)
    assert "overall_score" in completeness_report
    assert "required_score" in completeness_report
    assert "recommended_score" in completeness_report
    assert "missing_required" in completeness_report
    assert "missing_recommended" in completeness_report
    
    # Check that required fields are correctly identified as missing
    assert len(completeness_report["missing_required"]) > 0
    assert "location.address" in completeness_report["missing_required"]

def test_synthesis_agent():
    """Test the synthesis agent."""
    with patch("agents.validation.synthesis_agent.logging"):
        agent = SynthesisAgent()
        
        # Create test data
        restaurant_data = {
            "restaurant_id": "test_id",
            "basic_info": {
                "name": {
                    "value": "Test Restaurant",
                    "sources": ["src_1234"],
                    "confidence": 0.9
                }
            }
        }
        
        validation_issues = [
            {
                "field": "operating_hours[0]",
                "error_type": "inconsistent_hours",
                "error_msg": "Open time (22:00) is after or same as close time (21:00)"
            }
        ]
        
        consistency_issues = [
            {
                "field": "basic_info.name",
                "issue_type": "minor_variation",
                "description": "Restaurant name has minor variations across sources",
                "sources": ["src_1234", "src_5678"],
                "severity": "low"
            }
        ]
        
        completeness_report = {
            "overall_score": 0.5,
            "required_score": 0.6,
            "recommended_score": 0.4,
            "missing_required": ["location.address"],
            "missing_recommended": ["basic_info.description"],
            "data_gaps": [
                {
                    "field": "menu.categories",
                    "gap_type": "incomplete_menu",
                    "description": "Menu has very few categories",
                    "priority": "medium"
                }
            ]
        }
        
        enhanced_data = agent.process(restaurant_data, validation_issues, consistency_issues, completeness_report)
        
        # Check that synthesis worked
        assert isinstance(enhanced_data, dict)
        assert "metadata" in enhanced_data
        assert "confidence_score" in enhanced_data["metadata"]
        assert "synthesis_applied" in enhanced_data["metadata"]
        assert enhanced_data["metadata"]["synthesis_applied"] is True
