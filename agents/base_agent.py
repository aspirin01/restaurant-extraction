"""Base class for all extraction agents."""

import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from core.config import Config
from core.schema import SourcedValue

class BaseAgent(ABC):
    """Base class for all agents in the extraction pipeline."""
    
    def __init__(self, model_path: Optional[str] = None):
        """Initialize the agent with a model path.
        
        Args:
            model_path: Path to the model file. If None, uses the default from Config.
        """
        self.model_path = model_path or Config.SLM_MODEL_PATH
        self.logger = logging.getLogger(f"agent.{self.__class__.__name__}")
        self._load_model()
    
    @abstractmethod
    def _load_model(self) -> None:
        """Load the model for this agent."""
        pass
    
    @abstractmethod
    def process(self, input_data: Any) -> Any:
        """Process input data and return results.
        
        Args:
            input_data: The input data to process.
            
        Returns:
            Processed output data.
        """
        pass
    
    def create_sourced_value(self, value: Any, source_id: str, confidence: float) -> SourcedValue:
        """Create a sourced value with confidence score.
        
        Args:
            value: The extracted value.
            source_id: ID of the source.
            confidence: Confidence score for the extraction.
            
        Returns:
            A SourcedValue object.
        """
        return SourcedValue(
            value=value,
            sources=[source_id],
            confidence=confidence
        )
    
    def log_extraction(self, entity_id: str, field: str, success: bool, error: Optional[str] = None) -> None:
        """Log extraction attempt.
        
        Args:
            entity_id: ID of the entity being processed.
            field: Field being extracted.
            success: Whether extraction was successful.
            error: Error message if extraction failed.
        """
        if success:
            self.logger.info(f"Extracted {field} for {entity_id}")
        else:
            self.logger.error(f"Failed to extract {field} for {entity_id}: {error}")