#!/usr/bin/env python3
"""Script to run tests for the restaurant extraction pipeline."""

import os
import sys
import pytest

def main():
    """Run the tests."""
    # Add the project root to the Python path
    project_root = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, project_root)
    
    # Run the tests
    pytest.main(["-xvs", "tests"])

if __name__ == "__main__":
    main()
