#!/usr/bin/env python3
"""Test if imports are working correctly."""

import sys
print(f"Python version: {sys.version}")
print(f"Python path: {sys.path}")

try:
    from agents.base_agent import BaseAgent
    print("Successfully imported BaseAgent")
except ImportError as e:
    print(f"Failed to import BaseAgent: {e}")

try:
    from agents.discovery.crawler_agent import CrawlerAgent
    print("Successfully imported CrawlerAgent")
except ImportError as e:
    print(f"Failed to import CrawlerAgent: {e}")

try:
    from orchestration.pipeline import ExtractionPipeline
    print("Successfully imported ExtractionPipeline")
except ImportError as e:
    print(f"Failed to import ExtractionPipeline: {e}")
