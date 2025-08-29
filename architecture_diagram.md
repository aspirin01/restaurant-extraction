# Multi-Agent Restaurant Information Extraction Pipeline - Architecture

## High-Level Architecture Diagram

```mermaid
flowchart TD
    subgraph "Data Sources"
        DS1["Websites"]
        DS2["Online Platforms"]
        DS3["Public Datasets"]
        DS4["Unstructured Documents"]
    end

    subgraph "Discovery Layer"
        D1["Source Discovery Agent<br/>(SLM)"]
        D2["URL/Document Crawler<br/>(SLM)"]
        D3["Content Classifier<br/>(SLM)"]
    end

    subgraph "Extraction Layer (Parallel Processing)"
        E1["Menu<br/>Extraction<br/>(SLM)"]
        E2["Contact<br/>Extraction<br/>(SLM)"]
        E3["Location<br/>Extraction<br/>(SLM)"]
        E4["Hours<br/>Extraction<br/>(SLM)"]
        E5["Reviews<br/>Extraction<br/>(SLM)"]
    end

    subgraph "Validation Layer"
        V1["Schema Validator<br/>(SLM)"]
        V2["Consistency Checker<br/>(SLM)"]
        V3["Completeness Evaluator<br/>(SLM)"]
        V4["Synthesis Agent<br/>(LLM - Optional)"]
    end

    subgraph "Storage Layer"
        S1["Document Store<br/>(Raw Content)"]
        S2["Structured DB<br/>(Validated Data)"]
    end

    subgraph "Orchestration"
        O["Pipeline Orchestrator"]
    end

    %% Discovery flow
    DS1 & DS2 & DS3 & DS4 --> D1
    D1 --> D2
    D2 --> D3
    D2 --> S1

    %% Extraction flow - parallel processing
    D3 --> E1
    D3 --> E2
    D3 --> E3
    D3 --> E4
    D3 --> E5

    %% Data integration
    E1 & E2 & E3 & E4 & E5 --> DI["Data Integration"]

    %% Validation flow
    DI --> V1
    V1 --> V2
    V2 --> V3
    V3 --> V4

    %% Storage flow
    V1 -- "Invalid Data" --> S1
    V4 --> S2

    %% Orchestration connections
    O <--> D1 & D2 & D3
    O <--> E1 & E2 & E3 & E4 & E5
    O <--> DI
    O <--> V1 & V2 & V3 & V4
    O <--> S1 & S2

    %% Query processing
    QP["Query Processor"] --> D1
    QP --> E3
    O <--> QP

    %% Error handling
    EH["Error Handler"] <--> O

    classDef sources fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef discovery fill:#d5e8d4,stroke:#82b366,stroke-width:1px;
    classDef extraction fill:#dae8fc,stroke:#6c8ebf,stroke-width:1px;
    classDef validation fill:#ffe6cc,stroke:#d79b00,stroke-width:1px;
    classDef storage fill:#f8cecc,stroke:#b85450,stroke-width:1px;
    classDef orchestration fill:#e1d5e7,stroke:#9673a6,stroke-width:1px;

    class DS1,DS2,DS3,DS4 sources;
    class D1,D2,D3 discovery;
    class E1,E2,E3,E4,E5,DI extraction;
    class V1,V2,V3,V4 validation;
    class S1,S2 storage;
    class O,QP,EH orchestration;
```

## Architecture Components

### Data Sources
- **Websites**: Restaurant websites with menu, contact, and location information
- **Online Platforms**: Aggregators like Zomato, Swiggy, and TripAdvisor
- **Public Datasets**: Government data, open datasets, and public records
- **Unstructured Documents**: PDFs, images, and other unstructured content

### Discovery Layer
- **Source Discovery Agent**: Identifies potential data sources containing restaurant information
- **URL/Document Crawler**: Fetches content from identified sources with rate limiting and access policies
- **Content Classifier**: Analyzes and categorizes content for specialized extraction

### Extraction Layer
- **Menu Extraction Agent**: Extracts menu items, prices, descriptions, and categories
- **Contact Info Extraction Agent**: Extracts phone numbers, email addresses, and social media handles
- **Location Extraction Agent**: Extracts address components and geocodes locations
- **Hours Extraction Agent**: Extracts and standardizes operating hours
- **Reviews Extraction Agent**: Extracts ratings, reviews, and customer feedback

### Validation Layer
- **Schema Validator**: Ensures data conforms to the unified schema
- **Consistency Checker**: Detects contradictions across multiple data sources
- **Completeness Evaluator**: Assesses profile completeness and identifies gaps
- **Synthesis Agent**: Optional LLM-based agent for resolving ambiguities and enhancing data quality

### Storage Layer
- **Document Store**: MongoDB for storing raw content and extraction metadata
- **Structured Database**: PostgreSQL for storing validated restaurant profiles

### Orchestration
- **Pipeline Orchestrator**: Central component that coordinates the entire extraction process
- **Query Processor**: Parses user queries and extracts location information
- **Error Handler**: Implements recovery strategies and graceful degradation
- **Monitoring System**: Tracks system performance and agent accuracy

## Data Flow

1. **Query Processing**: User query is processed to extract location information
2. **Source Discovery**: The Source Discovery Agent identifies potential data sources based on the query
3. **Content Acquisition**: The URL/Document Crawler fetches content from identified sources
4. **Raw Storage**: Raw content is immediately stored in the Document Store for archiving
5. **Content Classification**: The Content Classifier categorizes content for specialized extraction
6. **Parallel Extraction**: Multiple extraction agents process the content simultaneously:
   - Menu Extraction Agent extracts menu items, prices, and categories
   - Contact Extraction Agent extracts phone numbers, email, and social media
   - Location Extraction Agent extracts address components with query-based targeting
   - Hours Extraction Agent extracts and standardizes operating hours
   - Reviews Extraction Agent extracts ratings and reviews
7. **Data Integration**: Results from all extraction agents are merged into a unified structure
8. **Schema Validation**: The Schema Validator ensures data conforms to the unified schema
9. **Consistency Checking**: The Consistency Checker detects contradictions across sources
10. **Completeness Evaluation**: The Completeness Evaluator assesses profile completeness
11. **Data Synthesis**: The Synthesis Agent (optional) enhances data quality and resolves ambiguities
12. **Storage**: Validated data is stored in the Structured Database
13. **Error Handling**: Throughout the process, errors are captured and recovery strategies applied

## Key Technical Features

- **Asynchronous Processing**: Parallel execution of extraction tasks using asyncio
- **Location-Aware Extraction**: Extraction is targeted based on query location
- **Error Handling**: Comprehensive error recovery with graceful degradation
- **Source Traceability**: Every data point is linked to its source with confidence scores
- **Data Integration**: Merging information from multiple sources with conflict resolution
- **Validation Pipeline**: Multi-stage validation ensures data quality and consistency
- **Specialized SLMs**: Small Language Models optimized for specific extraction tasks
- **Optional LLM Synthesis**: Large Language Model for complex ambiguity resolution
- **Scalable Architecture**: Designed for horizontal scaling with stateless components
