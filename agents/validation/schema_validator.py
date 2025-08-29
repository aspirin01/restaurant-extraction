"""Agent for validating data against the unified schema."""

from typing import Dict, List, Optional, Tuple

from agents.base_agent import BaseAgent
from core.schema import RestaurantSchema
from pydantic import ValidationError

class SchemaValidatorAgent(BaseAgent):
    """Agent for validating extracted data against the unified schema."""
    
    def _load_model(self) -> None:
        """Load the SLM model for schema validation."""
        self.logger.info(f"Loading schema validation model from {self.model_path}")
        # self.model = load_slm_model(self.model_path)
    
    def process(self, restaurant_data: Dict[str, any]) -> Tuple[bool, Dict[str, any], List[Dict[str, any]]]:
        """Validate restaurant data against the unified schema.
        
        Args:
            restaurant_data: Extracted restaurant data.
            
        Returns:
            Tuple of (is_valid, validated_data, validation_issues).
        """
        try:
            # Basic validation using Pydantic schema
            validated_data = RestaurantSchema(**restaurant_data).dict()
            
            # Additional validation using SLM
            validation_issues = self._validate_with_slm(validated_data)
            
            is_valid = len(validation_issues) == 0
            
            return is_valid, validated_data, validation_issues
            
        except ValidationError as e:
            # Handle Pydantic validation errors
            issues = []
            for error in e.errors():
                issues.append({
                    "field": ".".join(str(loc) for loc in error["loc"]),
                    "error_type": error["type"],
                    "error_msg": error["msg"]
                })
            
            return False, restaurant_data, issues
    
    def _validate_with_slm(self, data: Dict[str, any]) -> List[Dict[str, any]]:
        """Perform additional validation using SLM.
        
        Args:
            data: Restaurant data that passed basic schema validation.
            
        Returns:
            List of validation issues.
        """
        # In a real implementation, this would use the SLM for advanced validation
        # For the prototype, we'll perform some basic checks
        
        issues = []
        
        # Check for required fields with low confidence
        if data.get("basic_info", {}).get("name", {}).get("confidence", 1.0) < 0.7:
            issues.append({
                "field": "basic_info.name",
                "error_type": "low_confidence",
                "error_msg": "Name has low confidence score"
            })
        
        # Check for inconsistent operating hours
        hours = data.get("operating_hours", [])
        for i, day_hours in enumerate(hours):
            if day_hours.get("open_time") and day_hours.get("close_time"):
                if day_hours["open_time"] >= day_hours["close_time"]:
                    issues.append({
                        "field": f"operating_hours[{i}]",
                        "error_type": "inconsistent_hours",
                        "error_msg": f"Open time ({day_hours['open_time']}) is after or same as close time ({day_hours['close_time']})"
                    })
        
        return issues