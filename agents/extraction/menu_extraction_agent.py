"""Agent for extracting menu information."""

from typing import Dict, List, Optional

from agents.base_agent import BaseAgent

class MenuExtractionAgent(BaseAgent):
    """Agent for extracting menu information from restaurant content."""
    
    def _load_model(self) -> None:
        """Load the SLM model for menu extraction."""
        self.logger.info(f"Loading menu extraction model from {self.model_path}")
        # self.model = load_slm_model(self.model_path)
    
    def process(self, content: Dict[str, any]) -> Dict[str, any]:
        """Extract menu information from content.
        
        Args:
            content: Dictionary containing raw content and metadata.
            
        Returns:
            Dictionary with extracted menu information.
        """
        source_id = content["source_id"]
        raw_content = content["raw_content"]
        
        # In a real implementation, this would use the SLM to extract menu items
        # For the prototype, we'll return dummy data
        
        # Extract menu categories
        categories = self._extract_categories(raw_content)
        
        # Extract items for each category
        menu = {
            "last_updated": "2023-07-15T12:00:00Z",
            "categories": []
        }
        
        for category_name in categories:
            category = {
                "name": category_name,
                "items": self._extract_items(raw_content, category_name)
            }
            menu["categories"].append(category)
        
        menu["sources"] = [source_id]
        menu["confidence"] = 0.85
        
        return menu
    
    def _extract_categories(self, content: any) -> List[str]:
        """Extract menu categories from content.
        
        Args:
            content: Raw content.
            
        Returns:
            List of category names.
        """
        # In a real implementation, this would use the SLM
        # For the prototype, we'll return dummy categories
        return ["Appetizers", "Main Course", "Desserts", "Beverages"]
    
    def _extract_items(self, content: any, category: str) -> List[Dict[str, any]]:
        """Extract menu items for a category.
        
        Args:
            content: Raw content.
            category: Category name.
            
        Returns:
            List of menu items.
        """
        # In a real implementation, this would use the SLM
        # For the prototype, we'll return dummy items
        items = []
        
        if category == "Appetizers":
            items = [
                {
                    "name": "Paneer Tikka",
                    "description": "Marinated cottage cheese grilled to perfection",
                    "price": 250.0,
                    "currency": "INR",
                    "vegetarian": True,
                    "vegan": False,
                    "spice_level": 2,
                    "popular": True,
                    "sources": ["src_1234"],
                    "confidence": 0.9
                },
                {
                    "name": "Chicken 65",
                    "description": "Spicy deep-fried chicken",
                    "price": 300.0,
                    "currency": "INR",
                    "vegetarian": False,
                    "vegan": False,
                    "spice_level": 4,
                    "popular": True,
                    "sources": ["src_1234"],
                    "confidence": 0.85
                }
            ]
        elif category == "Main Course":
            items = [
                {
                    "name": "Butter Chicken",
                    "description": "Chicken in rich tomato and butter gravy",
                    "price": 450.0,
                    "currency": "INR",
                    "vegetarian": False,
                    "vegan": False,
                    "spice_level": 3,
                    "popular": True,
                    "sources": ["src_1234"],
                    "confidence": 0.95
                }
            ]
        
        return items
