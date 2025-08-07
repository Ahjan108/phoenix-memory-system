# AI-03: Evolution Tracker

## Overview

The Evolution Tracker module provides sophisticated change detection and evolution monitoring capabilities for the Phoenix Memory System. It tracks how entities evolve over time, detects trends, and predicts future states based on historical patterns.

## Features

- **Change Detection**: Track and analyze changes in any type of data
- **Trend Analysis**: Automatically detect trends in entity evolution
- **Future Prediction**: Predict future states based on historical patterns
- **Multi-Entity Monitoring**: Track evolution across multiple entities simultaneously
- **Complex Data Support**: Handle numeric, string, boolean, and complex object changes
- **Statistical Analysis**: Comprehensive statistics and pattern recognition
- **Risk Assessment**: Identify potential risk factors in evolution patterns

## Installation

```bash
# Install dependencies (none required - uses Python standard library)
pip install -r requirements.txt
```

## Quick Start

```python
from module import Module

# Initialize the evolution tracker
tracker = Module()

# Track a change
result = tracker.process({
    "operation": "track_change",
    "params": {
        "entity_id": "user_123",
        "entity_type": "user",
        "change_type": "activity_level",
        "old_value": 5,
        "new_value": 8
    }
})

# Get evolution history
history = tracker.process({
    "operation": "get_evolution_history",
    "params": {
        "entity_id": "user_123",
        "days": 7
    }
})
```

## API Reference

### Operations

#### `track_change`
Track a change event for an entity.

**Parameters:**
- `entity_id` (str): Unique identifier for the entity
- `entity_type` (str): Type of entity (user, system, feature, etc.)
- `change_type` (str): Type of change being tracked
- `old_value` (any): Previous value
- `new_value` (any): New value
- `metadata` (dict, optional): Additional metadata

**Returns:**
```json
{
    "status": "success",
    "result": {
        "event_tracked": true,
        "magnitude": 0.6,
        "timestamp": "2024-01-15T10:30:00"
    }
}
```

#### `get_evolution_history`
Retrieve evolution history for an entity.

**Parameters:**
- `entity_id` (str): Entity to get history for
- `days` (int): Number of days to look back (default: 7)

**Returns:**
```json
{
    "status": "success",
    "result": {
        "entity_id": "user_123",
        "history": [...],
        "total_events": 15,
        "days_covered": 7
    }
}
```

#### `get_trends`
Get detected trends for entities.

**Parameters:**
- `entity_id` (str, optional): Filter by specific entity
- `trend_type` (str, optional): Filter by trend type

**Returns:**
```json
{
    "status": "success",
    "result": {
        "trends": [...],
        "total_trends": 8
    }
}
```

#### `predict_future_state`
Predict future state based on evolution patterns.

**Parameters:**
- `entity_id` (str): Entity to predict for
- `horizon_hours` (int): Prediction horizon in hours (default: 24)

**Returns:**
```json
{
    "status": "success",
    "result": {
        "prediction_time": "2024-01-16T10:30:00",
        "primary_trend": {...},
        "predicted_change": {...},
        "risk_factors": [...],
        "reliability": 0.85
    }
}
```

#### `get_statistics`
Get comprehensive evolution tracking statistics.

**Returns:**
```json
{
    "status": "success",
    "result": {
        "total_events": 1250,
        "total_trends": 45,
        "high_confidence_trends": 32,
        "recent_activity": 18,
        "confidence_rate": 0.71,
        "activity_rate": 0.75
    }
}
```

## Change Magnitude Calculation

The system automatically calculates change magnitude based on data type:

### Numeric Values
```python
magnitude = abs((new_value - old_value) / old_value)
```

### String Values
```python
# Uses Levenshtein-like distance
changes = character_differences + length_difference
magnitude = changes / max_length
```

### Boolean Values
```python
magnitude = 1.0 if old_value != new_value else 0.0
```

### Complex Objects
```python
# Converts to JSON and compares as strings
magnitude = string_magnitude(json_old, json_new)
```

## Trend Detection

### Trend Types
- **linear**: Consistent increase or decrease
- **steady**: Stable with minimal variation
- **volatile**: High variance in changes
- **irregular**: No clear pattern

### Trend Directions
- **increasing**: Upward trend
- **decreasing**: Downward trend  
- **stable**: No significant change
- **volatile**: Highly variable

### Confidence Calculation
```python
confidence = (data_points_factor + variance_factor) / 2
```

## Examples

### Basic Change Tracking
```python
# Track user activity increase
tracker.process({
    "operation": "track_change",
    "params": {
        "entity_id": "user_alice",
        "entity_type": "user",
        "change_type": "login_frequency",
        "old_value": 3,
        "new_value": 7
    }
})
```

### System Performance Monitoring
```python
# Track system response time improvement
tracker.process({
    "operation": "track_change",
    "params": {
        "entity_id": "api_server",
        "entity_type": "system",
        "change_type": "response_time",
        "old_value": 250.5,
        "new_value": 180.2,
        "metadata": {"measurement_method": "avg_over_1hour"}
    }
})
```

### Configuration Evolution
```python
# Track configuration changes
old_config = {"timeout": 30, "retries": 3}
new_config = {"timeout": 45, "retries": 5, "cache": True}

tracker.process({
    "operation": "track_change",
    "params": {
        "entity_id": "app_config",
        "entity_type": "configuration",
        "change_type": "settings_update",
        "old_value": old_config,
        "new_value": new_config
    }
})
```

## Configuration

```json
{
    "db_path": "evolution_tracker.db",
    "evolution_window_hours": 24,
    "min_data_points": 3,
    "trend_confidence_threshold": 0.5,
    "debug": false,
    "timeout": 30
}
```

## Performance

- **Database**: SQLite with optimized indexes
- **Memory Usage**: Minimal with efficient caching
- **Processing Speed**: Real-time change tracking
- **Scalability**: Handles thousands of entities and events
- **Storage**: Compressed event storage with metadata

## Testing

Run the test suite:

```bash
python test_ai_03.py
```

The test suite includes:
- Change magnitude calculation tests
- Trend detection algorithm tests
- Prediction accuracy tests
- Database performance tests
- Multi-entity tracking tests

## Use Cases

### Business Intelligence
- Revenue trend analysis
- Customer behavior evolution
- Market performance tracking
- KPI monitoring and prediction

### System Monitoring
- Performance degradation detection
- Resource usage evolution
- Error rate trend analysis
- Capacity planning

### User Experience
- User engagement evolution
- Feature adoption tracking
- Satisfaction trend analysis
- Behavioral pattern changes

### DevOps
- Deployment impact tracking
- Code quality evolution
- Bug frequency trends
- Team productivity analysis

## Integration

The Evolution Tracker integrates with:

- **Monitoring Systems**: Real-time change detection
- **Analytics Platforms**: Trend data export
- **Alert Systems**: Anomaly-based notifications
- **Reporting Tools**: Evolution reports and dashboards
- **ML Pipelines**: Feature engineering for predictions

## Troubleshooting

### Common Issues

1. **Low Trend Detection**
   - Increase data points collection
   - Reduce minimum data points threshold
   - Check change magnitude sensitivity

2. **Inaccurate Predictions**
   - Ensure sufficient historical data
   - Verify trend confidence levels
   - Consider external factors

3. **Performance Issues**
   - Optimize database indexes
   - Implement data retention policies
   - Use batch processing for bulk changes

## License

This module is part of the Phoenix Memory System and follows the same license terms.

## Version History

- **1.0.0**: Initial release with change tracking, trend detection, and future prediction