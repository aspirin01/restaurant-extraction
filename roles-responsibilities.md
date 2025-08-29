
## II. Agent Roles and Responsibilities

### Discovery Layer
1. **Source Discovery Agent (SLM)**
   - Identifies potential data sources containing restaurant information
   - Prioritizes sources based on relevance, freshness, and completeness
   - Maintains a registry of known reliable sources
   - Outputs: Ranked list of data source URLs/identifiers

2. **URL/Document Crawler (SLM)**
   - Fetches content from identified sources
   - Handles different access methods (API, web scraping, file reading)
   - Manages rate limiting and access policies
   - Outputs: Raw content from sources

3. **Content Classifier (SLM)**
   - Analyzes raw content to identify restaurant-related information
   - Classifies content by type (menu, contact info, reviews, etc.)
   - Filters out irrelevant information
   - Outputs: Classified content chunks with metadata

### Extraction Layer
4. **Menu Extraction Agent (SLM)**
   - Specializes in identifying and parsing menu items
   - Extracts dish names, prices, descriptions, categories
   - Standardizes menu format across sources
   - Outputs: Structured menu data

5. **Contact Info Extraction Agent (SLM)**
   - Extracts phone numbers, email addresses, social media handles
   - Validates contact information format
   - Resolves conflicting contact information
   - Outputs: Standardized contact details

6. **Location Extraction Agent (SLM)**
   - Extracts address components (street, city, state, postal code)
   - Geocodes addresses to latitude/longitude
   - Normalizes location data across formats
   - Outputs: Standardized location information

7. **Hours Extraction Agent (SLM)**
   - Identifies operating hours information
   - Standardizes time formats and handles special hours
   - Resolves ambiguities in time representations
   - Outputs: Structured operating hours

8. **Reviews Extraction Agent (SLM)**
   - Extracts customer reviews and ratings
   - Aggregates ratings across sources
   - Identifies key sentiment patterns
   - Outputs: Structured review data

### Validation Layer
9. **Schema Validator (SLM)**
   - Ensures extracted data conforms to unified schema
   - Identifies missing required fields
   - Flags data type mismatches
   - Outputs: Validation report with issues

10. **Consistency Checker (SLM)**
    - Detects contradictions across data sources
    - Identifies outliers in numerical data
    - Flags potential data quality issues
    - Outputs: Consistency report with confidence scores

11. **Completeness Evaluator (SLM)**
    - Assesses overall completeness of restaurant profile
    - Identifies information gaps
    - Prioritizes missing information for re-extraction
    - Outputs: Completeness score and gap analysis

12. **Synthesis Agent (LLM - Optional)**
    - Resolves complex ambiguities across sources
    - Fills information gaps through inference
    - Generates natural language descriptions
    - Outputs: Enhanced restaurant profiles

### Orchestration Components
13. **Task Scheduler**
    - Manages execution sequence of agents
    - Handles parallel processing where possible
    - Implements backoff strategies for failed tasks
    - Outputs: Task execution status

14. **Agent Coordinator**
    - Routes data between agents
    - Manages agent dependencies
    - Handles agent versioning and deployment
    - Outputs: Agent coordination logs

15. **Error Handler**
    - Captures and classifies errors
    - Implements recovery strategies
    - Logs detailed error context
    - Outputs: Error reports and recovery status

16. **Monitoring System**
    - Tracks system performance metrics
    - Monitors agent accuracy and efficiency
    - Alerts on system degradation
    - Outputs: Performance dashboards and alerts