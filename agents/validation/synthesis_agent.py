"""Agent for synthesizing and enhancing restaurant profiles."""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

from agents.base_agent import BaseAgent
from core.config import Config

class SynthesisAgent(BaseAgent):
    """Agent for synthesizing and enhancing restaurant profiles."""
    
    def __init__(self, model_path: Optional[str] = None):
        """Initialize the agent with a model path.
        
        Args:
            model_path: Path to the model file. If None, uses the default LLM from Config.
        """
        # Override to use LLM instead of SLM
        self.model_path = model_path or Config.LLM_MODEL_PATH
        self.logger = logging.getLogger(f"agent.{self.__class__.__name__}")
        self._load_model()
    
    def _load_model(self) -> None:
        """Load the LLM model for synthesis."""
        self.logger.info(f"Loading synthesis model from {self.model_path}")
        # self.model = load_llm_model(self.model_path)
    
    def process(self, restaurant_data: Dict[str, Any], validation_issues: List[Dict[str, Any]],
               consistency_issues: List[Dict[str, Any]], completeness_report: Dict[str, Any]) -> Dict[str, Any]:
        """Synthesize and enhance restaurant profile.
        
        Args:
            restaurant_data: Validated restaurant data.
            validation_issues: Schema validation issues.
            consistency_issues: Consistency check issues.
            completeness_report: Completeness evaluation report.
            
        Returns:
            Enhanced restaurant data.
        """
        enhanced_data = restaurant_data.copy()
        
        # Resolve validation issues where possible
        if validation_issues:
            enhanced_data = self._resolve_validation_issues(enhanced_data, validation_issues)
        
        # Resolve consistency issues
        if consistency_issues:
            enhanced_data = self._resolve_consistency_issues(enhanced_data, consistency_issues)
        
        # Fill in gaps where possible
        if completeness_report:
            enhanced_data = self._fill_data_gaps(enhanced_data, completeness_report)
        
        # Generate natural language description if missing
        if not enhanced_data.get("basic_info", {}).get("description", {}).get("value"):
            enhanced_data = self._generate_description(enhanced_data)
        
        # Update metadata
        if "metadata" not in enhanced_data:
            enhanced_data["metadata"] = {}
            
        enhanced_data["metadata"]["updated_at"] = datetime.now().isoformat()
        enhanced_data["metadata"]["synthesis_applied"] = True
        
        # Calculate confidence score
        confidence_scores = self._calculate_confidence_scores(enhanced_data)
        enhanced_data["metadata"]["confidence_score"] = confidence_scores["overall"]
        
        return enhanced_data
    
    def _resolve_validation_issues(self, data: Dict[str, Any], issues: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Resolve validation issues where possible.
        
        Args:
            data: Restaurant data.
            issues: Validation issues.
            
        Returns:
            Updated restaurant data.
        """
        # In a real implementation, this would use the LLM to resolve issues
        # For the prototype, we'll make minimal corrections
        
        updated_data = data.copy()
        
        for issue in issues:
            if "field" not in issue:
                continue
                
            field_path = issue["field"].split(".")
            if len(field_path) < 2:
                continue
                
            # Example: Fix time format issues
            if field_path[0] == "operating_hours" and "inconsistent_hours" in issue.get("error_type", ""):
                try:
                    idx = int(field_path[1].strip("[]"))
                    if idx < len(updated_data.get("operating_hours", [])):
                        # Fix closing time to be after opening time
                        hours = updated_data["operating_hours"][idx]
                        if hours["open_time"] >= hours["close_time"]:
                            # Set closing time to be 8 hours after opening time
                            open_hour = int(hours["open_time"].split(":")[0])
                            close_hour = (open_hour + 8) % 24
                            hours["close_time"] = f"{close_hour:02d}:00"
                except (ValueError, IndexError):
                    pass
        
        return updated_data
    
    def _resolve_consistency_issues(self, data: Dict[str, Any], issues: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Resolve consistency issues across sources.
        
        Args:
            data: Restaurant data.
            issues: Consistency issues.
            
        Returns:
            Updated restaurant data.
        """
        # In a real implementation, this would use the LLM to resolve conflicts
        # For the prototype, we'll make minimal adjustments
        
        updated_data = data.copy()
        
        for issue in issues:
            if "field" not in issue or "severity" not in issue:
                continue
                
            # For high severity issues, adjust confidence scores
            if issue["severity"] == "high":
                field_path = issue["field"].split(".")
                if len(field_path) >= 2:
                    section = field_path[0]
                    field = field_path[1]
                    
                    if section in updated_data and field in updated_data[section]:
                        if isinstance(updated_data[section][field], dict) and "confidence" in updated_data[section][field]:
                            # Reduce confidence for conflicting data
                            updated_data[section][field]["confidence"] *= 0.8
        
        return updated_data
    
    def _fill_data_gaps(self, data: Dict[str, Any], completeness_report: Dict[str, Any]) -> Dict[str, Any]:
        """Fill in data gaps where possible.
        
        Args:
            data: Restaurant data.
            completeness_report: Completeness evaluation report.
            
        Returns:
            Updated restaurant data.
        """
        # In a real implementation, this would use the LLM to infer missing data
        # For the prototype, we'll make minimal additions
        
        updated_data = data.copy()
        
        # Add missing description if we have enough information
        if "basic_info" in updated_data and "name" in updated_data["basic_info"]:
            if "description" not in updated_data["basic_info"] or not updated_data["basic_info"]["description"].get("value"):
                name = updated_data["basic_info"]["name"].get("value", "")
                cuisine_types = []
                
                if "cuisine_types" in updated_data["basic_info"]:
                    for cuisine in updated_data["basic_info"]["cuisine_types"]:
                        if "value" in cuisine:
                            cuisine_types.append(cuisine["value"])
                
                if name and cuisine_types:
                    cuisine_str = ", ".join(cuisine_types)
                    description = f"{name} offers delicious {cuisine_str} cuisine in a welcoming atmosphere."
                    
                    updated_data["basic_info"]["description"] = {
                        "value": description,
                        "sources": ["synthesis"],
                        "confidence": 0.7
                    }
        
        return updated_data
    
    def _generate_description(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate natural language description for restaurant.
        
        Args:
            data: Restaurant data.
            
        Returns:
            Updated restaurant data with description.
        """
        # In a real implementation, this would use the LLM to generate a description
        # For the prototype, we'll create a simple template-based description
        
        updated_data = data.copy()
        
        name = updated_data.get("basic_info", {}).get("name", {}).get("value", "This restaurant")
        cuisines = []
        
        if "cuisine_types" in updated_data.get("basic_info", {}):
            for cuisine in updated_data["basic_info"]["cuisine_types"]:
                if "value" in cuisine:
                    cuisines.append(cuisine["value"])
        
        cuisine_str = ", ".join(cuisines) if cuisines else "various"
        
        location = updated_data.get("location", {}).get("address", {}).get("city", "")
        location_str = f" in {location}" if location else ""
        
        rating = updated_data.get("ratings_and_reviews", {}).get("aggregate_rating", {}).get("value")
        rating_str = f" with a {rating}/5 rating" if rating else ""
        
        description = f"{name} is a restaurant serving {cuisine_str} cuisine{location_str}{rating_str}."
        
        if "basic_info" not in updated_data:
            updated_data["basic_info"] = {}
            
        updated_data["basic_info"]["description"] = {
            "value": description,
            "sources": ["synthesis"],
            "confidence": 0.7
        }
        
        return updated_data
    
    def _calculate_confidence_scores(self, data: Dict[str, Any]) -> Dict[str, float]:
        """Calculate confidence scores for the restaurant profile.
        
        Args:
            data: Restaurant data.
            
        Returns:
            Dictionary of confidence scores.
        """
        # In a real implementation, this would calculate weighted confidence scores
        # For the prototype, we'll use a simple average of available scores
        
        scores = []
        
        # Collect all confidence scores
        for section_name, section in data.items():
            if not isinstance(section, dict):
                continue
                
            for field_name, field in section.items():
                if isinstance(field, dict) and "confidence" in field:
                    scores.append(field["confidence"])
                elif isinstance(field, list):
                    for item in field:
                        if isinstance(item, dict) and "confidence" in item:
                            scores.append(item["confidence"])
        
        # Calculate average
        overall_score = sum(scores) / len(scores) if scores else 0.5
        
        return {
            "overall": overall_score,
            "basic_info": overall_score * 0.9,  # Simplified for prototype
            "contact_info": overall_score * 0.95,
            "location": overall_score * 0.9,
            "menu": overall_score * 0.85,
            "reviews": overall_score * 0.8
        }
