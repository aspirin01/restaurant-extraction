#!/bin/bash
# Script to run tests for the restaurant extraction pipeline

# Set the Python path to include the project root
export PYTHONPATH=$PYTHONPATH:$(pwd)

# Run the tests
pytest -xvs tests
