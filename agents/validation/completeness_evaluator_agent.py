"""Agent for evaluating completeness of restaurant profiles."""

from typing import Dict, List, Optional, Tuple, Any

from agents.base_agent import BaseAgent

class CompletenessEvaluatorAgent(BaseAgent):
    """Agent for evaluating completeness of restaurant profiles."""
    
    # Define required fields for a complete restaurant profile
    REQUIRED_FIELDS = {
        "basic_info": ["name"],
        "contact_info": ["phone_numbers"],
        "location": ["address"],
        "operating_hours": [],  # At least one day required
        "menu": ["categories"]
    }
    
    # Define recommended fields for a high-quality restaurant profile
    RECOMMENDED_FIELDS = {
        "basic_info": ["description", "cuisine_types", "price_range"],
        "contact_info": ["email", "website"],
        "location": ["geo_coordinates"],
        "ratings_and_reviews": ["aggregate_rating"],
        "facilities_and_services": ["features"]
    }
    
    def _load_model(self) -> None:
        """Load the SLM model for completeness evaluation."""
        self.logger.info(f"Loading completeness evaluator model from {self.model_path}")
        # self.model = load_slm_model(self.model_path)
    
    def process(self, restaurant_data: Dict[str, Any]) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """Evaluate completeness of restaurant data.
        
        Args:
            restaurant_data: Extracted and validated restaurant data.
            
        Returns:
            Tuple of (updated_data, completeness_report).
        """
        updated_data = restaurant_data.copy()
        
        # Calculate completeness scores
        required_score, required_missing = self._calculate_required_completeness(restaurant_data)
        recommended_score, recommended_missing = self._calculate_recommended_completeness(restaurant_data)
        
        # Calculate overall completeness score (weighted average)
        overall_score = (required_score * 0.7) + (recommended_score * 0.3)
        
        # Update metadata
        if "metadata" not in updated_data:
            updated_data["metadata"] = {}
        
        updated_data["metadata"]["completeness_score"] = overall_score
        
        # Create completeness report
        completeness_report = {
            "overall_score": overall_score,
            "required_score": required_score,
            "recommended_score": recommended_score,
            "missing_required": required_missing,
            "missing_recommended": recommended_missing,
            "data_gaps": self._identify_data_gaps(restaurant_data)
        }
        
        return updated_data, completeness_report
    
    def _calculate_required_completeness(self, data: Dict[str, Any]) -> Tuple[float, List[str]]:
        """Calculate completeness score for required fields.
        
        Args:
            data: Restaurant data.
            
        Returns:
            Tuple of (score, missing_fields).
        """
        total_fields = 0
        present_fields = 0
        missing_fields = []
        
        for section, fields in self.REQUIRED_FIELDS.items():
            if section == "operating_hours":
                # Special case for operating hours
                total_fields += 1
                if section in data and isinstance(data[section], list) and len(data[section]) > 0:
                    present_fields += 1
                else:
                    missing_fields.append(f"{section}")
                continue
                
            if section not in data:
                total_fields += len(fields)
                missing_fields.extend([f"{section}.{field}" for field in fields])
                continue
                
            section_data = data[section]
            for field in fields:
                total_fields += 1
                if field in section_data and section_data[field]:
                    present_fields += 1
                else:
                    missing_fields.append(f"{section}.{field}")
        
        score = present_fields / total_fields if total_fields > 0 else 0.0
        return score, missing_fields
    
    def _calculate_recommended_completeness(self, data: Dict[str, Any]) -> Tuple[float, List[str]]:
        """Calculate completeness score for recommended fields.
        
        Args:
            data: Restaurant data.
            
        Returns:
            Tuple of (score, missing_fields).
        """
        total_fields = 0
        present_fields = 0
        missing_fields = []
        
        for section, fields in self.RECOMMENDED_FIELDS.items():
            if section not in data:
                total_fields += len(fields)
                missing_fields.extend([f"{section}.{field}" for field in fields])
                continue
                
            section_data = data[section]
            for field in fields:
                total_fields += 1
                if field in section_data and section_data[field]:
                    present_fields += 1
                else:
                    missing_fields.append(f"{section}.{field}")
        
        score = present_fields / total_fields if total_fields > 0 else 0.0
        return score, missing_fields
    
    def _identify_data_gaps(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify significant data gaps in restaurant profile.
        
        Args:
            data: Restaurant data.
            
        Returns:
            List of data gap dictionaries.
        """
        gaps = []
        
        # Check for menu gaps
        if "menu" in data and "categories" in data["menu"]:
            categories = data["menu"]["categories"]
            if len(categories) < 2:
                gaps.append({
                    "field": "menu.categories",
                    "gap_type": "incomplete_menu",
                    "description": "Menu has very few categories",
                    "priority": "medium"
                })
        
        # Check for operating hours gaps
        if "operating_hours" in data:
            hours = data["operating_hours"]
            if len(hours) < 7:
                missing_days = 7 - len(hours)
                gaps.append({
                    "field": "operating_hours",
                    "gap_type": "incomplete_hours",
                    "description": f"Missing operating hours for {missing_days} days",
                    "priority": "high"
                })
        
        # Check for reviews gaps
        if "ratings_and_reviews" in data and "reviews" in data["ratings_and_reviews"]:
            reviews = data["ratings_and_reviews"]["reviews"]
            if len(reviews) < 3:
                gaps.append({
                    "field": "ratings_and_reviews.reviews",
                    "gap_type": "few_reviews",
                    "description": "Very few reviews available",
                    "priority": "low"
                })
        
        return gaps
