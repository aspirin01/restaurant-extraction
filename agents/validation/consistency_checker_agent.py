"""Agent for checking consistency across data sources."""

from typing import Dict, List, Optional, Tuple, Any

from agents.base_agent import BaseAgent

class ConsistencyCheckerAgent(BaseAgent):
    """Agent for checking consistency of extracted data across sources."""
    
    def _load_model(self) -> None:
        """Load the SLM model for consistency checking."""
        self.logger.info(f"Loading consistency checker model from {self.model_path}")
        # self.model = load_slm_model(self.model_path)
    
    def process(self, restaurant_data: Dict[str, Any]) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """Check consistency of restaurant data across sources.
        
        Args:
            restaurant_data: Extracted and validated restaurant data.
            
        Returns:
            Tuple of (updated_data, consistency_issues).
        """
        consistency_issues = []
        updated_data = restaurant_data.copy()
        
        # Check basic info consistency
        self._check_name_consistency(updated_data, consistency_issues)
        self._check_cuisine_consistency(updated_data, consistency_issues)
        
        # Check contact info consistency
        self._check_phone_consistency(updated_data, consistency_issues)
        self._check_email_consistency(updated_data, consistency_issues)
        
        # Check location consistency
        self._check_address_consistency(updated_data, consistency_issues)
        self._check_geocoordinates_consistency(updated_data, consistency_issues)
        
        # Check hours consistency
        self._check_hours_consistency(updated_data, consistency_issues)
        
        # Check ratings consistency
        self._check_ratings_consistency(updated_data, consistency_issues)
        
        return updated_data, consistency_issues
    
    def _check_name_consistency(self, data: Dict[str, Any], issues: List[Dict[str, Any]]) -> None:
        """Check consistency of restaurant name across sources.
        
        Args:
            data: Restaurant data.
            issues: List to append consistency issues to.
        """
        # In a real implementation, this would check name variations across sources
        # For the prototype, we'll simulate a check
        
        name = data.get("basic_info", {}).get("name", {})
        if name and isinstance(name.get("sources"), list) and len(name.get("sources", [])) > 1:
            # Simulate a minor inconsistency in name
            issues.append({
                "field": "basic_info.name",
                "issue_type": "minor_variation",
                "description": "Restaurant name has minor variations across sources",
                "sources": name.get("sources", []),
                "severity": "low"
            })
    
    def _check_cuisine_consistency(self, data: Dict[str, Any], issues: List[Dict[str, Any]]) -> None:
        """Check consistency of cuisine types across sources.
        
        Args:
            data: Restaurant data.
            issues: List to append consistency issues to.
        """
        # In a real implementation, this would check cuisine classifications across sources
        pass
    
    def _check_phone_consistency(self, data: Dict[str, Any], issues: List[Dict[str, Any]]) -> None:
        """Check consistency of phone numbers across sources.
        
        Args:
            data: Restaurant data.
            issues: List to append consistency issues to.
        """
        # In a real implementation, this would check phone number variations across sources
        pass
    
    def _check_email_consistency(self, data: Dict[str, Any], issues: List[Dict[str, Any]]) -> None:
        """Check consistency of email addresses across sources.
        
        Args:
            data: Restaurant data.
            issues: List to append consistency issues to.
        """
        # In a real implementation, this would check email variations across sources
        pass
    
    def _check_address_consistency(self, data: Dict[str, Any], issues: List[Dict[str, Any]]) -> None:
        """Check consistency of addresses across sources.
        
        Args:
            data: Restaurant data.
            issues: List to append consistency issues to.
        """
        # In a real implementation, this would check address variations across sources
        address = data.get("location", {}).get("address", {})
        if address and isinstance(address.get("sources"), list) and len(address.get("sources", [])) > 1:
            # Simulate an address inconsistency
            issues.append({
                "field": "location.address",
                "issue_type": "conflicting_information",
                "description": "Address has significant variations across sources",
                "sources": address.get("sources", []),
                "severity": "medium"
            })
    
    def _check_geocoordinates_consistency(self, data: Dict[str, Any], issues: List[Dict[str, Any]]) -> None:
        """Check consistency of geo-coordinates across sources.
        
        Args:
            data: Restaurant data.
            issues: List to append consistency issues to.
        """
        # In a real implementation, this would check coordinate variations across sources
        pass
    
    def _check_hours_consistency(self, data: Dict[str, Any], issues: List[Dict[str, Any]]) -> None:
        """Check consistency of operating hours across sources.
        
        Args:
            data: Restaurant data.
            issues: List to append consistency issues to.
        """
        # In a real implementation, this would check hours variations across sources
        pass
    
    def _check_ratings_consistency(self, data: Dict[str, Any], issues: List[Dict[str, Any]]) -> None:
        """Check consistency of ratings across sources.
        
        Args:
            data: Restaurant data.
            issues: List to append consistency issues to.
        """
        # In a real implementation, this would check rating variations across sources
        ratings = data.get("ratings_and_reviews", {}).get("aggregate_rating", {})
        if ratings and isinstance(ratings.get("sources"), list) and len(ratings.get("sources", [])) > 1:
            # Simulate a rating inconsistency
            issues.append({
                "field": "ratings_and_reviews.aggregate_rating",
                "issue_type": "statistical_outlier",
                "description": "Rating varies significantly across sources",
                "sources": ratings.get("sources", []),
                "severity": "low"
            })
