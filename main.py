"""Main entry point for the restaurant extraction pipeline."""

import asyncio
import argparse
import logging
from typing import Optional

from orchestration.pipeline import ExtractionPipeline
from core.config import Config

def setup_logging() -> None:
    """Set up logging configuration."""
    logging.basicConfig(
        level=logging.DEBUG,  # Force DEBUG level for more detailed logs
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

async def main(query: Optional[str] = None) -> None:
    """Run the restaurant extraction pipeline.
    
    Args:
        query: Optional search query to focus discovery.
    """
    setup_logging()
    logger = logging.getLogger("main")
    
    logger.info("Initializing restaurant extraction pipeline")
    pipeline = ExtractionPipeline()
    
    logger.info(f"Running pipeline with query: {query}")
    results = await pipeline.run(query)
    
    logger.info(f"Pipeline execution completed in {results['execution_time']:.2f} seconds")
    logger.info(f"Sources discovered: {results['sources_discovered']}")
    logger.info(f"Sources crawled: {results['sources_crawled']}")
    logger.info(f"Validation success: {results['validation_success']}")
    
    if not results['validation_success']:
        logger.warning(f"Validation issues: {results['validation_issues']}")
    
    if 'completeness_score' in results:
        logger.info(f"Completeness score: {results['completeness_score']:.2f}")
    
    if 'consistency_issues' in results and results['consistency_issues'] > 0:
        logger.warning(f"Consistency issues: {results['consistency_issues']}")
    
    if 'storage_success' in results:
        if results['storage_success']:
            logger.info("Data storage completed successfully")
        else:
            logger.warning("Data storage failed")
    
    if 'location' in results:
        logger.info(f"Extracted information for restaurants in: {results['location']}")
        
    logger.info("Pipeline execution completed successfully")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Restaurant data extraction pipeline")
    parser.add_argument("--query", help="Search query to focus discovery")
    args = parser.parse_args()
    
    asyncio.run(main(args.query))