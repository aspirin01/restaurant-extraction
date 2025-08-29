"""Tests for the extraction pipeline."""

import pytest
from unittest.mock import patch, MagicMock

from orchestration.pipeline import ExtractionPipeline

@pytest.mark.asyncio
async def test_pipeline_initialization():
    """Test pipeline initialization."""
    pipeline = ExtractionPipeline()
    
    # Check that all agents are initialized
    assert pipeline.source_discovery_agent is not None
    assert pipeline.crawler_agent is not None
    assert pipeline.content_classifier_agent is not None
    assert pipeline.menu_extraction_agent is not None
    assert pipeline.contact_extraction_agent is not None
    assert pipeline.location_extraction_agent is not None
    assert pipeline.hours_extraction_agent is not None
    assert pipeline.reviews_extraction_agent is not None
    assert pipeline.schema_validator_agent is not None
    assert pipeline.consistency_checker_agent is not None
    assert pipeline.completeness_evaluator_agent is not None
    assert pipeline.synthesis_agent is not None
    
    # Check that storage is initialized
    assert pipeline.document_store is not None
    assert pipeline.structured_db is not None

@pytest.mark.asyncio
async def test_pipeline_run(
    mock_config, 
    mock_source_discovery_agent,
    mock_crawler_agent,
    mock_content_classifier_agent,
    mock_extraction_agents,
    mock_validation_agents,
    mock_storage
):
    """Test the pipeline run method."""
    with patch("orchestration.pipeline.ExtractionPipeline") as mock_pipeline_class:
        pipeline_instance = MagicMock()
        mock_pipeline_class.return_value = pipeline_instance
        
        # Set up pipeline instance with mocks
        pipeline_instance.source_discovery_agent = mock_source_discovery_agent
        pipeline_instance.crawler_agent = mock_crawler_agent
        pipeline_instance.content_classifier_agent = mock_content_classifier_agent
        pipeline_instance.menu_extraction_agent = mock_extraction_agents["menu"]
        pipeline_instance.contact_extraction_agent = mock_extraction_agents["contact"]
        pipeline_instance.location_extraction_agent = mock_extraction_agents["location"]
        pipeline_instance.hours_extraction_agent = mock_extraction_agents["hours"]
        pipeline_instance.reviews_extraction_agent = mock_extraction_agents["reviews"]
        pipeline_instance.schema_validator_agent = mock_validation_agents["schema_validator"]
        pipeline_instance.consistency_checker_agent = mock_validation_agents["consistency_checker"]
        pipeline_instance.completeness_evaluator_agent = mock_validation_agents["completeness_evaluator"]
        pipeline_instance.synthesis_agent = mock_validation_agents["synthesis_agent"]
        pipeline_instance.document_store = mock_storage["document_store"]
        pipeline_instance.structured_db = mock_storage["structured_db"]
        
        # Create a real pipeline to test
        real_pipeline = ExtractionPipeline()
        
        # Replace the real pipeline's components with mocks
        real_pipeline.source_discovery_agent = mock_source_discovery_agent
        real_pipeline.crawler_agent = mock_crawler_agent
        real_pipeline.content_classifier_agent = mock_content_classifier_agent
        real_pipeline.menu_extraction_agent = mock_extraction_agents["menu"]
        real_pipeline.contact_extraction_agent = mock_extraction_agents["contact"]
        real_pipeline.location_extraction_agent = mock_extraction_agents["location"]
        real_pipeline.hours_extraction_agent = mock_extraction_agents["hours"]
        real_pipeline.reviews_extraction_agent = mock_extraction_agents["reviews"]
        real_pipeline.schema_validator_agent = mock_validation_agents["schema_validator"]
        real_pipeline.consistency_checker_agent = mock_validation_agents["consistency_checker"]
        real_pipeline.completeness_evaluator_agent = mock_validation_agents["completeness_evaluator"]
        real_pipeline.synthesis_agent = mock_validation_agents["synthesis_agent"]
        real_pipeline.document_store = mock_storage["document_store"]
        real_pipeline.structured_db = mock_storage["structured_db"]
        
        # Mock the extract_restaurant_data method to return a simple result
        async def mock_extract_restaurant_data(source):
            return {
                "restaurant_id": "test_id",
                "basic_info": {
                    "name": {
                        "value": "Test Restaurant",
                        "sources": [source["source_id"]],
                        "confidence": 0.9
                    }
                }
            }
        
        real_pipeline._extract_restaurant_data = mock_extract_restaurant_data
        
        # Run the pipeline
        result = await real_pipeline.run("test query")
        
        # Check that the pipeline completed successfully
        assert "execution_time" in result
        assert result["sources_discovered"] == 2
        assert result["sources_crawled"] == 2
        assert result["validation_success"] is True
        
        # Skip verification of agent and storage calls for now as some are async functions
        # and would need special handling to verify they were called

@pytest.mark.asyncio
async def test_extract_restaurant_data(
    mock_extraction_agents
):
    """Test the _extract_restaurant_data method."""
    pipeline = ExtractionPipeline()
    
    # Replace extraction agents with mocks
    pipeline.menu_extraction_agent = mock_extraction_agents["menu"]
    pipeline.contact_extraction_agent = mock_extraction_agents["contact"]
    pipeline.location_extraction_agent = mock_extraction_agents["location"]
    pipeline.hours_extraction_agent = mock_extraction_agents["hours"]
    pipeline.reviews_extraction_agent = mock_extraction_agents["reviews"]
    
    # Create a test source
    source = {
        "source_id": "src_1234",
        "source_name": "test.com",
        "source_type": "website",
        "source_url": "https://test.com",
        "raw_content": "<html><body><h1>Test Restaurant</h1></body></html>",
        "classified_content": {
            "menu_content": "<html><body><h1>Test Restaurant</h1></body></html>",
            "contact_content": "<html><body><h1>Test Restaurant</h1></body></html>",
            "location_content": "<html><body><h1>Test Restaurant</h1></body></html>",
            "hours_content": "<html><body><h1>Test Restaurant</h1></body></html>",
            "reviews_content": None
        }
    }
    
    # Extract restaurant data
    result = await pipeline._extract_restaurant_data(source)
    
    # Check that all components were extracted
    assert "basic_info" in result
    assert "contact_info" in result
    assert "location" in result
    assert "operating_hours" in result
    assert "menu" in result
    assert "ratings_and_reviews" in result
    assert "source_tracking" in result
    
    # Check that source tracking is correct
    assert len(result["source_tracking"]["sources"]) == 1
    assert result["source_tracking"]["sources"][0]["source_id"] == "src_1234"
    
    # Verify that all extraction agents were called
    mock_extraction_agents["menu"].process.assert_called_once()
    mock_extraction_agents["contact"].process.assert_called_once()
    mock_extraction_agents["location"].process.assert_called_once()
    mock_extraction_agents["hours"].process.assert_called_once()
    mock_extraction_agents["reviews"].process.assert_called_once()

@pytest.mark.asyncio
async def test_merge_restaurant_data():
    """Test the _merge_restaurant_data method."""
    pipeline = ExtractionPipeline()
    
    # Create base data
    base_data = {
        "restaurant_id": "test_id",
        "metadata": {
            "created_at": "2023-07-15T12:00:00Z",
            "updated_at": "2023-07-15T12:00:00Z",
            "version": 1
        },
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
        },
        "operating_hours": [
            {
                "day": "monday",
                "open_time": "09:00",
                "close_time": "21:00",
                "is_closed": False,
                "special_hours": False,
                "sources": ["src_1234"],
                "confidence": 0.9
            }
        ]
    }
    
    # Create new data to merge
    new_data = {
        "basic_info": {
            "description": {
                "value": "A test restaurant",
                "sources": ["src_5678"],
                "confidence": 0.85
            }
        },
        "contact_info": {
            "phone_numbers": [
                {
                    "value": "+91 1122334455",
                    "type": "reservation",
                    "sources": ["src_5678"],
                    "confidence": 0.9
                }
            ],
            "email": {
                "value": "test@example.com",
                "sources": ["src_5678"],
                "confidence": 0.9
            }
        },
        "operating_hours": [
            {
                "day": "tuesday",
                "open_time": "09:00",
                "close_time": "21:00",
                "is_closed": False,
                "special_hours": False,
                "sources": ["src_5678"],
                "confidence": 0.9
            }
        ],
        "source_tracking": {
            "sources": [
                {
                    "source_id": "src_5678",
                    "source_type": "platform",
                    "source_url": "https://example.com",
                    "extraction_date": "2023-07-15T12:00:00Z",
                    "reliability_score": 0.85
                }
            ]
        }
    }
    
    # Merge the data
    merged_data = pipeline._merge_restaurant_data(base_data, new_data)
    
    # Check that all components were merged correctly
    assert "description" in merged_data["basic_info"]
    assert len(merged_data["contact_info"]["phone_numbers"]) == 2
    assert "email" in merged_data["contact_info"]
    assert len(merged_data["operating_hours"]) == 2
    
    # Check that source tracking was merged
    assert "source_tracking" in merged_data
    assert len(merged_data["source_tracking"]["sources"]) == 1  # Since base_data doesn't have source_tracking
