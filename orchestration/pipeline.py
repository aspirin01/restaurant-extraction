"""Main orchestration for the restaurant extraction pipeline."""

import asyncio
import logging
import time
from datetime import datetime
from typing import Dict, List, Optional, Any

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
from core.config import Config
from storage.document_store import DocumentStore
from storage.structured_db import StructuredDB

class ExtractionPipeline:
    """Main orchestration for the restaurant extraction pipeline."""
    
    def __init__(self):
        """Initialize the extraction pipeline."""
        self.logger = logging.getLogger("pipeline")
        
        # Initialize discovery agents
        self.source_discovery_agent = SourceDiscoveryAgent()
        self.crawler_agent = CrawlerAgent()
        self.content_classifier_agent = ContentClassifierAgent()
        
        # Initialize extraction agents
        self.menu_extraction_agent = MenuExtractionAgent()
        self.contact_extraction_agent = ContactExtractionAgent()
        self.location_extraction_agent = LocationExtractionAgent()
        self.hours_extraction_agent = HoursExtractionAgent()
        self.reviews_extraction_agent = ReviewsExtractionAgent()
        
        # Initialize validation agents
        self.schema_validator_agent = SchemaValidatorAgent()
        self.consistency_checker_agent = ConsistencyCheckerAgent()
        self.completeness_evaluator_agent = CompletenessEvaluatorAgent()
        self.synthesis_agent = SynthesisAgent()
        
        # Initialize storage
        self.document_store = DocumentStore(Config.DOCUMENT_STORE_URI)
        self.structured_db = StructuredDB(Config.STRUCTURED_DB_URI)
        
        # Pipeline state
        self.active_tasks = 0
        self.max_concurrent_tasks = Config.MAX_CONCURRENT_EXTRACTIONS
    
    async def run(self, query: Optional[str] = None) -> Dict[str, any]:
        """Run the extraction pipeline.
        
        Args:
            query: Optional search query to focus discovery.
            
        Returns:
            Dictionary with pipeline execution results.
        """
        start_time = time.time()
        self.logger.info(f"Starting extraction pipeline with query: {query}")
        
        # Parse location from query if present
        location_info = self._parse_location_from_query(query)
        self.logger.info(f"Extracted location from query: {location_info}")
        
        # Phase 1: Discovery
        sources = self.source_discovery_agent.process(query)
        self.logger.info(f"Discovered {len(sources)} potential sources")
        
        # Store sources in document store
        await self.document_store.store_sources(sources)
        
        # Phase 2: Content Acquisition
        crawled_sources = await self.crawler_agent.process(sources)
        successful_sources = [s for s in crawled_sources if s.get("crawl_success", True)]
        self.logger.info(f"Successfully crawled {len(successful_sources)} out of {len(sources)} sources")
        
        # Store raw content in document store
        for source in successful_sources:
            await self.document_store.store_raw_content(source["source_id"], source["raw_content"])
        
        # Phase 3: Content Classification
        classified_sources = self.content_classifier_agent.process(successful_sources)
        self.logger.info(f"Classified content from {len(classified_sources)} sources")
        
        # Phase 4: Parallel Extraction
        restaurant_data = {
            "restaurant_id": f"rest_{int(time.time())}",  # Generate a unique ID
            "metadata": {
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
                "version": 1,
                "confidence_score": 0.8,
                "completeness_score": 0.7,
                "query": query,
                "location_info": location_info
            },
            "facilities_and_services": {
                "features": [],
                "payment_methods": [],
                "delivery_options": {
                    "offers_delivery": False,
                    "delivery_platforms": [],
                    "sources": [],
                    "confidence": 0.5
                },
                "reservation_options": {
                    "accepts_reservations": False,
                    "reservation_platforms": [],
                    "sources": [],
                    "confidence": 0.5
                }
            }
        }
        
        # Process each source in parallel
        extraction_tasks = []
        
        for source in classified_sources:
            if not source.get("classification_success", False):
                continue
                
            # Add location info to source
            source["metadata"] = {
                "location_info": location_info,
                "query": query
            }
                
            # Extract all components in parallel
            extraction_tasks.append(self._extract_restaurant_data(source))
        
        # Wait for all extraction tasks to complete with error handling
        extracted_data_list = []
        try:
            # Use gather with return_exceptions=True to prevent one failing task from stopping all others
            results = await asyncio.gather(*extraction_tasks, return_exceptions=True)
            
            # Process results, handling any exceptions
            for result in results:
                if isinstance(result, Exception):
                    self.logger.error(f"Extraction task failed: {str(result)}")
                else:
                    extracted_data_list.append(result)
                    
            self.logger.info(f"Successfully completed {len(extracted_data_list)} out of {len(extraction_tasks)} extraction tasks")
            
            if not extracted_data_list:
                self.logger.warning("No extraction tasks completed successfully")
                
        except Exception as e:
            self.logger.error(f"Error during parallel extraction: {str(e)}")
        
        # Merge extracted data from all sources
        for extracted_data in extracted_data_list:
            try:
                restaurant_data = self._merge_restaurant_data(restaurant_data, extracted_data)
            except Exception as e:
                self.logger.error(f"Error merging data: {str(e)}")
        
        # Phase 5: Validation
        try:
            is_valid, validated_data, validation_issues = self.schema_validator_agent.process(restaurant_data)
            if is_valid:
                self.logger.info("Schema validation successful")
            else:
                self.logger.warning(f"Schema validation failed with {len(validation_issues)} issues")
                for issue in validation_issues:
                    self.logger.debug(f"Validation issue: {issue['field']} - {issue['error_type']} - {issue['error_msg']}")
        except Exception as e:
            self.logger.error(f"Error during schema validation: {str(e)}")
            is_valid = False
            validated_data = restaurant_data
            validation_issues = [{"field": "general", "error_type": "validation_error", "error_msg": str(e)}]
        
        # Phase 6: Consistency Checking
        try:
            updated_data, consistency_issues = self.consistency_checker_agent.process(validated_data)
            if consistency_issues:
                self.logger.warning(f"Found {len(consistency_issues)} consistency issues")
                for issue in consistency_issues:
                    self.logger.debug(f"Consistency issue: {issue['field']} - {issue['issue_type']} - {issue.get('description', 'No description')}")
            else:
                self.logger.info("No consistency issues found")
        except Exception as e:
            self.logger.error(f"Error during consistency checking: {str(e)}")
            updated_data = validated_data
            consistency_issues = [{"field": "general", "issue_type": "consistency_error", "description": str(e)}]
        
        # Phase 7: Completeness Evaluation
        try:
            updated_data, completeness_report = self.completeness_evaluator_agent.process(updated_data)
            completeness_score = completeness_report.get("overall_score", 0.0)
            self.logger.info(f"Completeness score: {completeness_score:.2f}")
        except Exception as e:
            self.logger.error(f"Error during completeness evaluation: {str(e)}")
            completeness_report = {"overall_score": 0.0, "required_score": 0.0, "recommended_score": 0.0}
            completeness_score = 0.0
        
        if completeness_score < Config.MIN_COMPLETENESS_THRESHOLD:
            self.logger.warning(f"Completeness score below threshold ({Config.MIN_COMPLETENESS_THRESHOLD})")
            if "missing_required" in completeness_report:
                self.logger.debug(f"Missing required fields: {', '.join(completeness_report['missing_required'])}")
        
        # Phase 8: Synthesis (Optional)
        if not is_valid or completeness_score < Config.MIN_COMPLETENESS_THRESHOLD:
            self.logger.info("Applying synthesis to enhance data quality")
            try:
                enhanced_data = self.synthesis_agent.process(
                    updated_data, validation_issues, consistency_issues, completeness_report
                )
                self.logger.info("Data quality enhanced through synthesis")
            except Exception as e:
                self.logger.error(f"Error during synthesis: {str(e)}")
                enhanced_data = updated_data
                # Add synthesis error to metadata
                if "metadata" not in enhanced_data:
                    enhanced_data["metadata"] = {}
                enhanced_data["metadata"]["synthesis_error"] = str(e)
        else:
            enhanced_data = updated_data
            self.logger.info("Synthesis not needed, data quality is good")
        
        # Phase 9: Storage
        storage_success = False
        try:
            if is_valid or enhanced_data.get("metadata", {}).get("completeness_score", 0) >= Config.MIN_COMPLETENESS_THRESHOLD:
                self.logger.info("Storing validated restaurant data")
                await self.structured_db.store_restaurant(enhanced_data)
                storage_success = True
            else:
                self.logger.warning("Data quality below threshold, storing issues for review")
                await self.document_store.store_validation_issues(
                    restaurant_data.get("restaurant_id", "unknown"), 
                    validation_issues + consistency_issues
                )
                storage_success = True
        except Exception as e:
            self.logger.error(f"Error during storage: {str(e)}")
            storage_success = False
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        return {
            "execution_time": execution_time,
            "sources_discovered": len(sources),
            "sources_crawled": len(successful_sources),
            "validation_success": is_valid,
            "completeness_score": completeness_score,
            "validation_issues": len(validation_issues),
            "consistency_issues": len(consistency_issues),
            "storage_success": storage_success,
            "location": enhanced_data.get("location", {}).get("address", {}).get("city", "Unknown")
        }
        
    async def _extract_restaurant_data(self, source: Dict[str, any]) -> Dict[str, any]:
        """Extract restaurant data from a classified source.
        
        Args:
            source: Classified source dictionary.
            
        Returns:
            Extracted restaurant data.
        """
        # Get location info from metadata if available
        location_info = {}
        if "metadata" in source and "location_info" in source["metadata"]:
            location_info = source["metadata"]["location_info"]
        
        # Add location info to source for extraction agents
        source_with_location = {**source, "location_info": location_info}
        
        # Extract all components
        menu_data = self.menu_extraction_agent.process(source_with_location)
        contact_data = self.contact_extraction_agent.process(source_with_location)
        location_data = self.location_extraction_agent.process(source_with_location)
        hours_data = self.hours_extraction_agent.process(source_with_location)
        reviews_data = self.reviews_extraction_agent.process(source_with_location)
        
        # Combine into a restaurant profile
        restaurant_data = {
            "restaurant_id": f"rest_{source['source_id']}_{int(time.time())}",
            "metadata": {
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
                "version": 1,
                "confidence_score": 0.8,
                "completeness_score": 0.7
            },
            "basic_info": {
                "name": {
                    "value": source.get("source_name", "Unknown Restaurant"),
                    "sources": [source["source_id"]],
                    "confidence": 0.8
                }
            },
            "contact_info": contact_data,
            "location": location_data,
            "operating_hours": hours_data,
            "menu": menu_data,
            "ratings_and_reviews": reviews_data,
            "facilities_and_services": {
                "features": [],
                "payment_methods": [],
                "delivery_options": {
                    "offers_delivery": False,
                    "delivery_platforms": [],
                    "sources": [source["source_id"]],
                    "confidence": 0.5
                },
                "reservation_options": {
                    "accepts_reservations": False,
                    "reservation_platforms": [],
                    "sources": [source["source_id"]],
                    "confidence": 0.5
                }
            },
            "source_tracking": {
                "sources": [
                    {
                        "source_id": source["source_id"],
                        "source_type": source["source_type"],
                        "source_url": source["source_url"],
                        "extraction_date": datetime.now().isoformat(),
                        "reliability_score": source.get("confidence", 0.8)
                    }
                ],
                "extraction_metadata": {
                    "extraction_pipeline_version": "1.0.0",
                    "extraction_duration_ms": 0,
                    "agent_versions": {
                        "menu_extraction": "1.0.0",
                        "contact_extraction": "1.0.0",
                        "location_extraction": "1.0.0",
                        "hours_extraction": "1.0.0",
                        "reviews_extraction": "1.0.0"
                    }
                }
            }
        }
        
        return restaurant_data
    
    def _parse_location_from_query(self, query: Optional[str]) -> Dict[str, str]:
        """Parse location information from the query.
        
        Args:
            query: The search query.
            
        Returns:
            Dictionary with location information.
        """
        if not query:
            return {"city": "", "state": "", "country": "India"}
            
        # Simple location extraction from query
        # In a real implementation, this would use more sophisticated NLP
        query = query.lower()
        
        # Check for common Indian cities
        cities = {
            "delhi": {"city": "Delhi", "state": "Delhi", "country": "India", "region": "North India"},
            "new delhi": {"city": "New Delhi", "state": "Delhi", "country": "India", "region": "North India"},
            "mumbai": {"city": "Mumbai", "state": "Maharashtra", "country": "India", "region": "West India"},
            "bangalore": {"city": "Bangalore", "state": "Karnataka", "country": "India", "region": "South India"},
            "bengaluru": {"city": "Bangalore", "state": "Karnataka", "country": "India", "region": "South India"},
            "hyderabad": {"city": "Hyderabad", "state": "Telangana", "country": "India", "region": "South India"},
            "chennai": {"city": "Chennai", "state": "Tamil Nadu", "country": "India", "region": "South India"},
            "kolkata": {"city": "Kolkata", "state": "West Bengal", "country": "India", "region": "East India"},
            "pune": {"city": "Pune", "state": "Maharashtra", "country": "India", "region": "West India"},
            "jaipur": {"city": "Jaipur", "state": "Rajasthan", "country": "India", "region": "North India"},
            "ahmedabad": {"city": "Ahmedabad", "state": "Gujarat", "country": "India", "region": "West India"}
        }
        
        for city, info in cities.items():
            if city in query:
                return info
                
        # Default to India if no specific city is found
        return {"city": "", "state": "", "country": "India"}
    
    def _merge_restaurant_data(self, base_data: Dict[str, any], new_data: Dict[str, any]) -> Dict[str, any]:
        """Merge restaurant data from multiple sources.
        
        Args:
            base_data: Base restaurant data.
            new_data: New data to merge.
            
        Returns:
            Merged restaurant data.
        """
        merged_data = base_data.copy()
        
        # Merge basic info
        if "basic_info" in new_data:
            if "basic_info" not in merged_data:
                merged_data["basic_info"] = {}
                
            for key, value in new_data["basic_info"].items():
                if key not in merged_data["basic_info"]:
                    merged_data["basic_info"][key] = value
                elif isinstance(value, dict) and "sources" in value and "sources" in merged_data["basic_info"][key]:
                    # Merge sourced values
                    merged_data["basic_info"][key]["sources"].extend(value["sources"])
        
        # Merge contact info
        if "contact_info" in new_data:
            if "contact_info" not in merged_data:
                merged_data["contact_info"] = new_data["contact_info"]
            else:
                # Merge phone numbers
                if "phone_numbers" in new_data["contact_info"]:
                    if "phone_numbers" not in merged_data["contact_info"]:
                        merged_data["contact_info"]["phone_numbers"] = []
                    merged_data["contact_info"]["phone_numbers"].extend(new_data["contact_info"]["phone_numbers"])
                
                # Merge other contact fields
                for key in ["email", "website"]:
                    if key in new_data["contact_info"] and key not in merged_data["contact_info"]:
                        merged_data["contact_info"][key] = new_data["contact_info"][key]
        
        # Merge location
        if "location" in new_data and "location" not in merged_data:
            merged_data["location"] = new_data["location"]
        
        # Merge hours
        if "operating_hours" in new_data:
            if "operating_hours" not in merged_data:
                merged_data["operating_hours"] = new_data["operating_hours"]
            else:
                merged_data["operating_hours"].extend(new_data["operating_hours"])
        
        # Merge menu
        if "menu" in new_data and "menu" not in merged_data:
            merged_data["menu"] = new_data["menu"]
        
        # Merge reviews
        if "ratings_and_reviews" in new_data:
            if "ratings_and_reviews" not in merged_data:
                merged_data["ratings_and_reviews"] = new_data["ratings_and_reviews"]
            elif "reviews" in new_data["ratings_and_reviews"]:
                if "reviews" not in merged_data["ratings_and_reviews"]:
                    merged_data["ratings_and_reviews"]["reviews"] = []
                merged_data["ratings_and_reviews"]["reviews"].extend(new_data["ratings_and_reviews"]["reviews"])
        
        # Merge source tracking
        if "source_tracking" in new_data and "sources" in new_data["source_tracking"]:
            if "source_tracking" not in merged_data:
                merged_data["source_tracking"] = {"sources": []}
            if "sources" not in merged_data["source_tracking"]:
                merged_data["source_tracking"]["sources"] = []
            
            merged_data["source_tracking"]["sources"].extend(new_data["source_tracking"]["sources"])
        
        return merged_data