# Multi-Agent Restaurant Information Extraction Pipeline

A resilient multi-agent pipeline that autonomously discovers and extracts information about restaurants in India from diverse data sources.

## Architecture

The system uses a layered architecture with specialized Small Language Models (SLMs) as micro-agents for domain-specific extraction tasks:

1. **Discovery Layer**: Finds and retrieves content from various sources
2. **Extraction Layer**: Extracts specific information components in parallel
3. **Validation Layer**: Ensures data quality, consistency, and completeness
4. **Storage Layer**: Persists structured data and metadata

## Key Features

- **SLM-focused**: Uses specialized Small Language Models for frequent extraction tasks
- **Scalable**: Designed for parallel processing with async operations
- **Resilient**: Includes comprehensive error handling and recovery strategies
- **Traceable**: Every data point includes source information and confidence scores
- **Extensible**: Modular architecture allows adding new agents and data sources

## Getting Started

### Prerequisites

- Python 3.9+
- MongoDB (for document store)
- PostgreSQL (for structured database)
- Redis (for metadata repository)

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/aspirin01/restaurant-extraction.git
   cd restaurant-extraction
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Project Structure

```
restaurant-extraction/
├── agents/                  # Agent implementations
│   ├── discovery/           # Discovery layer agents
│   ├── extraction/          # Extraction layer agents
│   └── validation/          # Validation layer agents
├── core/                    # Core modules
├── orchestration/           # Pipeline orchestration
├── storage/                 # Data storage modules
├── tests/                   # Test suite
├── main.py                  # Main entry point
├── run_tests.sh             # Test runner script
└── requirements.txt         # Dependencies
```

### Running the Pipeline

```bash
python main.py --query "restaurants in bangalore"
```

### Running Tests

```bash
# Method 1: Using the provided script
./run_tests.sh

# Method 2: Setting PYTHONPATH manually
export PYTHONPATH=$PYTHONPATH:$(pwd)
pytest -xvs tests

# Method 3: Using the Python script
python run_tests.py
```

## Agent Roles

### Discovery Layer
- **Source Discovery Agent**: Identifies potential data sources
- **URL/Document Crawler**: Fetches content from sources
- **Content Classifier**: Categorizes content for extraction

### Extraction Layer
- **Menu Extraction Agent**: Extracts menu items, prices, etc.
- **Contact Info Extraction Agent**: Extracts phone numbers, email, etc.
- **Location Extraction Agent**: Extracts address components
- **Hours Extraction Agent**: Extracts operating hours
- **Reviews Extraction Agent**: Extracts ratings and reviews

### Validation Layer
- **Schema Validator**: Ensures data conforms to unified schema
- **Consistency Checker**: Detects contradictions across sources
- **Completeness Evaluator**: Assesses profile completeness
- **Synthesis Agent (LLM)**: Resolves ambiguities and fills gaps

## Data Schema

The unified schema includes:
- Basic restaurant information
- Contact details
- Location data
- Operating hours
- Menu items
- Ratings and reviews
- Facilities and services
- Source tracking metadata

## Architecture Diagram

```
┌───────────────────────────────────────────────────────────────────────────────┐
│                                Data Sources                                   │
│                                                                               │
│   ┌───────────┐        ┌───────────┐        ┌───────────┐      ┌───────────┐  │
│   │  Websites  │        │ Platforms │        │ Datasets  │      │ Documents │  │
│   └─────┬─────┘        └─────┬─────┘        └─────┬─────┘      └─────┬─────┘  │
└─────────┼───────────────────┼───────────────────┼───────────────────┼─────────┘
          │                   │                   │                   │
          ▼                   ▼                   ▼                   ▼
┌───────────────────────────────────────────────────────────────────────────────┐
│                                Discovery Layer                                │
│                                                                               │
│   ┌─────────────────────┐    ┌─────────────────┐    ┌─────────────────────┐   │
│   │ Source Discovery    │───▶│ URL/Document    │───▶│ Content Classifier  │   │
│   │ Agent (SLM)         │    │ Crawler (SLM)   │    │ Agent (SLM)         │   │
│   └─────────────────────┘    └────────┬────────┘    └──────────┬──────────┘   │
│             ▲                         │                        │              │
└─────────────┼─────────────────────────┼────────────────────────┼──────────────┘
              │                         │                        │
┌─────────────┼─────────────────────────▼────────────────────────┼──────────────┐
│             │                  ┌─────────────┐                 │              │
│  ┌──────────┴──────────┐       │ Document    │                 │              │
│  │ Query Processor     │       │ Store       │                 │              │
│  └──────────┬──────────┘       └─────────────┘                 │              │
│             │                                                  │              │
│             │                                                  ▼              │
│             │         ┌──────────────────────────────────────────────────┐    │
│             │         │             Extraction Layer (Parallel)          │    │
│             │         │                                                  │    │
│             │         │  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐    │    │
│             └────────▶│  │ Menu   │ │Contact │ │Location│ │Hours   │    │    │
│                       │  │ Agent  │ │Agent   │ │Agent   │ │Agent   │    │    │
│                       │  └───┬────┘ └───┬────┘ └───┬────┘ └───┬────┘    │    │
│                       │      │          │          │          │          │    │
│                       │      └──────────┼──────────┼──────────┘          │    │
│                       │                 │          │                     │    │
│                       │                 ▼          ▼                     │    │
│                       │          ┌─────────────────────────┐             │    │
│                       │          │    Data Integration     │             │    │
│                       │          └────────────┬────────────┘             │    │
│                       └──────────────────────────────────────────────────┘    │
│                                              │                                │
└──────────────────────────────────────────────┼────────────────────────────────┘
                                               │
┌──────────────────────────────────────────────┼────────────────────────────────┐
│                                              ▼                                │
│                               Validation Layer                                │
│                                                                               │
│  ┌──────────────┐   ┌────────────────┐   ┌────────────────┐   ┌────────────┐  │
│  │    Schema    │──▶│  Consistency   │──▶│  Completeness  │──▶│ Synthesis  │  │
│  │  Validator   │   │    Checker     │   │   Evaluator    │   │   Agent    │  │
│  │    (SLM)     │   │     (SLM)      │   │     (SLM)      │   │   (LLM)    │  │
│  └──────┬───────┘   └────────────────┘   └────────────────┘   └──────┬─────┘  │
│         │                                                            │        │
└─────────┼────────────────────────────────────────────────────────────┼────────┘
          │                                                            │
┌─────────┼────────────────────────────────────────────────────────────┼────────┐
│         ▼                                                            ▼        │
│  ┌─────────────┐                                            ┌─────────────┐   │
│  │ Document    │                                            │ Structured  │   │
│  │ Store       │                                            │ Database    │   │
│  └─────────────┘                                            └─────────────┘   │
│                                                                               │
└───────────────────────────────────────────────────────────────────────────────┘

┌───────────────────────────────────────────────────────────────────────────────┐
│                           Pipeline Orchestrator                               │
│                                                                               │
│      Coordinates all components with comprehensive error handling             │
└───────────────────────────────────────────────────────────────────────────────┘
```

## Implementation Steps

### 1. Setup Project Structure

1. Create the basic directory structure
2. Initialize Python virtual environment
3. Create initial package files and `__init__.py` files
4. Set up configuration management in `core/config.py`

### 2. Define Core Schema

1. Define the unified restaurant schema in `core/schema.py`
2. Implement source tracking and confidence score structures
3. Create Pydantic models for validation
4. Define enums for standardized values

### 3. Implement Base Agent

1. Create abstract `BaseAgent` class
2. Define common agent interfaces and utilities
3. Implement model loading mechanism
4. Add logging and error handling

### 4. Implement Discovery Layer

1. Create `SourceDiscoveryAgent` for identifying data sources
2. Implement `CrawlerAgent` for fetching content
3. Build `ContentClassifierAgent` for categorizing content
4. Add async processing for parallel crawling

### 5. Implement Extraction Layer

1. Create specialized extraction agents:
   - `MenuExtractionAgent`
   - `ContactExtractionAgent`
   - `LocationExtractionAgent`
   - `HoursExtractionAgent`
   - `ReviewsExtractionAgent`
2. Implement domain-specific extraction logic
3. Add confidence scoring for extracted data

### 6. Implement Validation Layer

1. Create `SchemaValidatorAgent` for schema validation
2. Implement `ConsistencyCheckerAgent` for cross-source validation
3. Build `CompletenessEvaluatorAgent` for assessing data quality
4. Create optional `SynthesisAgent` for enhancing data quality

### 7. Implement Storage Layer

1. Create `DocumentStore` for raw content and metadata
2. Implement `StructuredDB` for validated restaurant data
3. Add data versioning and change tracking
4. Implement async storage operations

### 8. Build Orchestration Pipeline

1. Create main `ExtractionPipeline` class
2. Implement pipeline execution flow
3. Add parallel processing for extraction tasks
4. Implement error handling and recovery strategies

### 9. Add Query Processing

1. Implement query parsing for location extraction
2. Add location-aware extraction for targeted results
3. Create city and region detection logic
4. Ensure location information is propagated through the pipeline

### 10. Implement Error Handling

1. Add comprehensive try-except blocks
2. Implement graceful degradation for failing components
3. Add detailed error logging and reporting
4. Create recovery mechanisms for transient failures

### 11. Testing and Validation

1. Create unit tests for individual agents
2. Implement integration tests for the pipeline
3. Add mock fixtures for testing
4. Create test data and scenarios

### 12. Deployment and Scaling

1. Containerize the application
2. Set up database connections
3. Configure environment variables
4. Implement monitoring and logging
5. Add horizontal scaling capabilities
