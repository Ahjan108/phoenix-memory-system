# EN-01: Prompt Tracker Module

## Overview

The EN-01 Prompt Tracker module is a core component of the Phoenix Memory System's Engine layer. It provides comprehensive tracking and analysis capabilities for all prompts and their outcomes, enabling data-driven optimization of prompt performance.

## Features

### Core Functionality
- **Prompt Management**: Create, retrieve, update, and search prompts
- **Outcome Tracking**: Record and analyze outcomes for each prompt
- **Version Control**: Track prompt versions with change history
- **Analytics**: Record and retrieve performance metrics
- **Search & Filter**: Advanced search capabilities with multiple filters
- **Statistics**: Comprehensive reporting and analytics

### Database Schema
- **prompts**: Core prompt storage with metadata
- **outcomes**: Outcome tracking with scoring
- **prompt_versions**: Version control for prompts
- **analytics**: Performance metrics and analytics

## Installation

```bash
# No external dependencies required
# Uses SQLite for data storage
```

## Quick Start

```python
from module import Module

# Initialize the module
module = Module()

# Create a prompt
result = module.process({
    'operation': 'create_prompt',
    'params': {
        'prompt_text': 'Generate a creative story about space exploration',
        'prompt_type': 'creative',
        'prompt_version': '1.0',
        'tags': 'creative,story,space'
    }
})

prompt_id = result['result']

# Record an outcome
module.process({
    'operation': 'record_outcome',
    'params': {
        'prompt_id': prompt_id,
        'outcome_text': 'Generated story about Mars colonization',
        'success_score': 0.85,
        'quality_score': 0.78,
        'response_time': 2.3
    }
})

# Get statistics
stats = module.process({
    'operation': 'get_prompt_stats'
})
```

## API Reference

### Operations

#### create_prompt
Creates a new prompt record.

**Parameters:**
- `prompt_text` (str): The prompt text
- `prompt_type` (str): Type of prompt (e.g., 'general', 'creative', 'technical')
- `prompt_version` (str): Version identifier
- `metadata` (dict, optional): Additional metadata
- `tags` (str, optional): Comma-separated tags
- `source` (str, optional): Source of the prompt

**Returns:** prompt_id (str)

#### get_prompt
Retrieves a prompt by ID.

**Parameters:**
- `prompt_id` (str): Unique identifier for the prompt

**Returns:** prompt_data (dict)

#### update_prompt
Updates an existing prompt.

**Parameters:**
- `prompt_id` (str): Unique identifier for the prompt
- `**kwargs`: Fields to update (prompt_text, prompt_type, prompt_version, metadata, tags, source)

**Returns:** success (bool)

#### record_outcome
Records an outcome for a prompt.

**Parameters:**
- `prompt_id` (str): ID of the prompt
- `outcome_text` (str, optional): The outcome text
- `outcome_type` (str): Type of outcome ('response', 'error', 'partial', 'timeout')
- `success_score` (float): Success score (0.0 to 1.0)
- `quality_score` (float): Quality score (0.0 to 1.0)
- `response_time` (float, optional): Response time in seconds
- `metadata` (dict, optional): Additional metadata
- `feedback` (str, optional): Feedback text

**Returns:** outcome_id (str)

#### get_outcomes
Retrieves outcomes, optionally filtered by prompt_id.

**Parameters:**
- `prompt_id` (str, optional): Filter by specific prompt
- `limit` (int): Maximum number of results

**Returns:** outcomes_list (list)

#### create_prompt_version
Creates a new version of a prompt.

**Parameters:**
- `prompt_id` (str): ID of the prompt
- `prompt_text` (str): New prompt text
- `version_number` (int): Version number
- `changes_description` (str, optional): Description of changes
- `created_by` (str, optional): Who created this version

**Returns:** success (bool)

#### get_prompt_versions
Retrieves all versions of a prompt.

**Parameters:**
- `prompt_id` (str): ID of the prompt

**Returns:** versions_list (list)

#### record_analytics
Records analytics for a prompt.

**Parameters:**
- `prompt_id` (str): ID of the prompt
- `metric_name` (str): Name of the metric
- `metric_value` (float): Value of the metric
- `metric_unit` (str, optional): Unit of measurement
- `metadata` (dict, optional): Additional metadata

**Returns:** success (bool)

#### get_analytics
Retrieves analytics data.

**Parameters:**
- `prompt_id` (str, optional): Filter by specific prompt
- `metric_name` (str, optional): Filter by metric name
- `limit` (int): Maximum number of results

**Returns:** analytics_list (list)

#### search_prompts
Searches prompts with various filters.

**Parameters:**
- `query` (str, optional): Text to search in prompt_text
- `prompt_type` (str, optional): Filter by prompt type
- `tags` (str, optional): Filter by tags
- `limit` (int): Maximum number of results

**Returns:** prompts_list (list)

#### get_prompt_stats
Gets comprehensive statistics about prompts.

**Parameters:** None

**Returns:** stats_dict (dict)

#### generate_test_data
Generates test data for development and testing.

**Parameters:**
- `num_prompts` (int): Number of test prompts to create

**Returns:** success_message (str)

## Database Schema

### prompts Table
```sql
CREATE TABLE prompts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prompt_id VARCHAR(64) UNIQUE NOT NULL,
    prompt_text TEXT NOT NULL,
    prompt_type VARCHAR(50),
    prompt_version VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSON,
    tags TEXT,
    source VARCHAR(100)
);
```

### outcomes Table
```sql
CREATE TABLE outcomes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prompt_id VARCHAR(64) NOT NULL,
    outcome_id VARCHAR(64) UNIQUE NOT NULL,
    outcome_text TEXT,
    outcome_type VARCHAR(50),
    success_score REAL DEFAULT 0.0,
    quality_score REAL DEFAULT 0.0,
    response_time REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSON,
    feedback TEXT,
    FOREIGN KEY (prompt_id) REFERENCES prompts (prompt_id)
);
```

### prompt_versions Table
```sql
CREATE TABLE prompt_versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prompt_id VARCHAR(64) NOT NULL,
    version_number INTEGER NOT NULL,
    prompt_text TEXT NOT NULL,
    changes_description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(100),
    FOREIGN KEY (prompt_id) REFERENCES prompts (prompt_id)
);
```

### analytics Table
```sql
CREATE TABLE analytics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prompt_id VARCHAR(64),
    metric_name VARCHAR(50) NOT NULL,
    metric_value REAL,
    metric_unit VARCHAR(20),
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSON,
    FOREIGN KEY (prompt_id) REFERENCES prompts (prompt_id)
);
```

## Performance

### Indexes
The module creates indexes on key fields for optimal performance:
- `idx_prompts_prompt_id`: Primary prompt lookup
- `idx_prompts_type`: Filter by prompt type
- `idx_prompts_created_at`: Time-based queries
- `idx_outcomes_prompt_id`: Outcome lookup by prompt
- `idx_outcomes_success_score`: Score-based filtering
- `idx_outcomes_quality_score`: Quality-based filtering
- `idx_analytics_prompt_id`: Analytics lookup by prompt
- `idx_analytics_metric_name`: Metric-based filtering

### Performance Metrics
- **Database Operations**: <10ms for single record operations
- **Search Operations**: <100ms for complex queries
- **Statistics Generation**: <50ms for comprehensive stats
- **Test Data Generation**: ~100 records/second

## Testing

Run the comprehensive test suite:

```bash
cd modules/EN-01
python3 test_en_01.py
```

The test suite includes:
- 23 comprehensive test cases
- Coverage of all operations
- Edge case handling
- Performance testing
- Data integrity validation

## Examples

See the `examples/` directory for detailed usage examples:
- `example_1.py`: Basic operations
- `example_2.py`: Advanced features
- `example_3.py`: Real-world patterns

## Configuration

The module can be configured via a JSON config file:

```json
{
    "db_path": "prompt_tracker.db",
    "log_level": "INFO",
    "max_connections": 10
}
```

## Error Handling

The module includes comprehensive error handling:
- Database connection failures
- Invalid operation parameters
- Data validation errors
- Performance degradation warnings

## Logging

The module uses Python's logging system with configurable levels:
- INFO: Normal operations
- WARNING: Performance issues
- ERROR: Operation failures
- DEBUG: Detailed debugging information

## Dependencies

- Python 3.7+
- sqlite3 (built-in)
- uuid (built-in)
- json (built-in)
- logging (built-in)

## License

Part of the Phoenix Memory System - Engine Layer

## Version History

- v1.0.0: Initial release with full functionality
  - Complete prompt tracking system
  - Outcome recording and analysis
  - Version control for prompts
  - Analytics and statistics
  - Comprehensive test suite 