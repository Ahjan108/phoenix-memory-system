# EN-02: Mirror Mode Module

## Overview

The EN-02 Mirror Mode module is a core component of the Phoenix Memory System's Engine layer. It simulates user's decision style for personalized interactions, enabling the system to predict and mirror user behavior patterns.

## Features

### Core Functionality
- **User Profile Management**: Create, retrieve, and update user profiles with decision characteristics
- **Decision Pattern Tracking**: Record and analyze user decision patterns
- **Mirror Sessions**: Manage prediction and learning sessions
- **Decision Prediction**: Predict user decisions based on historical patterns and profile characteristics
- **Prediction Validation**: Track prediction accuracy and results
- **Comprehensive Analytics**: Detailed statistics and performance metrics

### Database Schema
- **user_profiles**: User characteristics and decision preferences
- **decision_patterns**: Historical decision data and patterns
- **mirror_sessions**: Session management and tracking
- **prediction_results**: Prediction accuracy and validation data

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

# Create a user profile
module.process({
    'operation': 'create_user_profile',
    'params': {
        'user_id': 'user_001',
        'decision_style': 'analytical',
        'personality_type': 'introvert',
        'communication_preference': 'detailed',
        'risk_tolerance': 0.3,
        'decision_speed': 0.7,
        'detail_oriented': 0.8
    }
})

# Record a decision pattern
module.process({
    'operation': 'record_decision_pattern',
    'params': {
        'user_id': 'user_001',
        'decision_type': 'binary',
        'decision_context': 'Should I invest in this project?',
        'decision_outcome': 'yes',
        'confidence_level': 0.8,
        'response_time': 3.2
    }
})

# Predict a decision
prediction = module.process({
    'operation': 'predict_decision',
    'params': {
        'user_id': 'user_001',
        'decision_context': 'Should I proceed with the new feature?',
        'decision_type': 'binary'
    }
})

print(f"Predicted: {prediction['result']['predicted_decision']}")
print(f"Confidence: {prediction['result']['confidence']:.2f}")
```

## API Reference

### Operations

#### create_user_profile
Creates a user profile for mirror mode.

**Parameters:**
- `user_id` (str): Unique identifier for the user
- `decision_style` (str): Style of decision making (e.g., 'analytical', 'intuitive', 'balanced')
- `personality_type` (str): Personality type (e.g., 'introvert', 'extrovert', 'neutral')
- `communication_preference` (str): Communication preference (e.g., 'direct', 'diplomatic', 'detailed')
- `risk_tolerance` (float): Risk tolerance level (0.0 to 1.0)
- `decision_speed` (float): Decision speed preference (0.0 to 1.0)
- `detail_oriented` (float): Detail orientation level (0.0 to 1.0)
- `metadata` (dict, optional): Additional metadata

**Returns:** success (bool)

#### get_user_profile
Retrieves a user profile by ID.

**Parameters:**
- `user_id` (str): Unique identifier for the user

**Returns:** user_profile_data (dict)

#### update_user_profile
Updates an existing user profile.

**Parameters:**
- `user_id` (str): Unique identifier for the user
- `**kwargs`: Fields to update (decision_style, personality_type, communication_preference, risk_tolerance, decision_speed, detail_oriented, metadata)

**Returns:** success (bool)

#### record_decision_pattern
Records a decision pattern for a user.

**Parameters:**
- `user_id` (str): ID of the user
- `decision_type` (str): Type of decision (e.g., 'binary', 'multiple_choice', 'open_ended')
- `decision_context` (str): Context of the decision
- `decision_outcome` (str): The decision made
- `confidence_level` (float): Confidence level (0.0 to 1.0)
- `response_time` (float, optional): Response time in seconds
- `metadata` (dict, optional): Additional metadata

**Returns:** pattern_id (str)

#### get_decision_patterns
Retrieves decision patterns, optionally filtered.

**Parameters:**
- `user_id` (str, optional): Filter by specific user
- `decision_type` (str, optional): Filter by decision type
- `limit` (int): Maximum number of results

**Returns:** patterns_list (list)

#### start_mirror_session
Starts a mirror mode session.

**Parameters:**
- `user_id` (str): ID of the user
- `session_type` (str): Type of session (e.g., 'prediction', 'learning', 'validation')
- `metadata` (dict, optional): Additional metadata

**Returns:** session_id (str)

#### end_mirror_session
Ends a mirror mode session.

**Parameters:**
- `session_id` (str): ID of the session
- `success_score` (float): Success score (0.0 to 1.0)
- `prediction_accuracy` (float): Prediction accuracy (0.0 to 1.0)
- `metadata` (dict, optional): Additional metadata

**Returns:** success (bool)

#### predict_decision
Predicts a user's decision based on their patterns.

**Parameters:**
- `user_id` (str): ID of the user
- `decision_context` (str): Context of the decision
- `decision_type` (str): Type of decision to predict
- `confidence_threshold` (float): Minimum confidence threshold

**Returns:** prediction_result (dict)

#### record_prediction_result
Records a prediction result.

**Parameters:**
- `session_id` (str): ID of the session
- `predicted_decision` (str): The predicted decision
- `actual_decision` (str): The actual decision made
- `accuracy_score` (float): Accuracy score (0.0 to 1.0)
- `confidence_score` (float): Confidence score (0.0 to 1.0)
- `metadata` (dict, optional): Additional metadata

**Returns:** prediction_id (str)

#### get_prediction_results
Retrieves prediction results.

**Parameters:**
- `session_id` (str, optional): Filter by specific session
- `limit` (int): Maximum number of results

**Returns:** results_list (list)

#### get_mirror_stats
Gets comprehensive statistics about mirror mode.

**Parameters:** None

**Returns:** stats_dict (dict)

#### generate_test_data
Generates test data for development and testing.

**Parameters:**
- `num_users` (int): Number of test users to create

**Returns:** success_message (str)

## Database Schema

### user_profiles Table
```sql
CREATE TABLE user_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id VARCHAR(64) UNIQUE NOT NULL,
    decision_style VARCHAR(50),
    personality_type VARCHAR(50),
    communication_preference VARCHAR(50),
    risk_tolerance REAL DEFAULT 0.5,
    decision_speed REAL DEFAULT 0.5,
    detail_oriented REAL DEFAULT 0.5,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSON
);
```

### decision_patterns Table
```sql
CREATE TABLE decision_patterns (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id VARCHAR(64) NOT NULL,
    pattern_id VARCHAR(64) UNIQUE NOT NULL,
    decision_type VARCHAR(50),
    decision_context TEXT,
    decision_outcome TEXT,
    confidence_level REAL DEFAULT 0.5,
    response_time REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSON,
    FOREIGN KEY (user_id) REFERENCES user_profiles (user_id)
);
```

### mirror_sessions Table
```sql
CREATE TABLE mirror_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id VARCHAR(64) UNIQUE NOT NULL,
    user_id VARCHAR(64) NOT NULL,
    session_type VARCHAR(50),
    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP,
    success_score REAL DEFAULT 0.0,
    prediction_accuracy REAL DEFAULT 0.0,
    metadata JSON,
    FOREIGN KEY (user_id) REFERENCES user_profiles (user_id)
);
```

### prediction_results Table
```sql
CREATE TABLE prediction_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id VARCHAR(64) NOT NULL,
    prediction_id VARCHAR(64) UNIQUE NOT NULL,
    predicted_decision TEXT,
    actual_decision TEXT,
    accuracy_score REAL DEFAULT 0.0,
    confidence_score REAL DEFAULT 0.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSON,
    FOREIGN KEY (session_id) REFERENCES mirror_sessions (session_id)
);
```

## Performance

### Indexes
The module creates indexes on key fields for optimal performance:
- `idx_user_profiles_user_id`: Primary user lookup
- `idx_user_profiles_decision_style`: Filter by decision style
- `idx_decision_patterns_user_id`: Pattern lookup by user
- `idx_decision_patterns_decision_type`: Filter by decision type
- `idx_mirror_sessions_user_id`: Session lookup by user
- `idx_mirror_sessions_session_type`: Filter by session type
- `idx_prediction_results_session_id`: Results lookup by session

### Performance Metrics
- **Database Operations**: <10ms for single record operations
- **Decision Prediction**: <50ms for pattern-based predictions
- **Session Management**: <5ms for session operations
- **Statistics Generation**: <20ms for comprehensive stats

## Testing

Run the comprehensive test suite:

```bash
cd modules/EN-02
python3 test_en_02.py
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
    "db_path": "mirror_mode.db",
    "log_level": "INFO",
    "max_connections": 10
}
```

## Error Handling

The module includes comprehensive error handling:
- Database connection failures
- Invalid operation parameters
- Data validation errors
- Prediction accuracy warnings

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
  - Complete user profile management
  - Decision pattern tracking and analysis
  - Mirror session management
  - Decision prediction capabilities
  - Comprehensive test suite 