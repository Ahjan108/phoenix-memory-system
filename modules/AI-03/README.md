# AI-03: Evolution Tracker

## Overview

The Evolution Tracker module provides comprehensive tracking and analysis of how entities change over time within the Phoenix Memory System. It monitors trends, detects anomalies, predicts future behavior, and compares evolutionary patterns across different entities.

## Features

- **Change Recording**: Track value changes for any entity over time
- **Trend Analysis**: Analyze growth patterns and directional changes
- **Anomaly Detection**: Identify unusual deviations from normal patterns
- **Trend Prediction**: Forecast future values based on historical data
- **Entity Comparison**: Compare evolution patterns across multiple entities
- **Performance Tracking**: Monitor system and module performance evolution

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

# Record changes
result = tracker.process({
    "operation": "record_change",
    "params": {
        "entity_id": "user_activity_score",
        "value": 85.5,
        "metadata": {"date": "2024-01-15", "type": "daily_score"}
    }
})

# Analyze trends
trends = tracker.process({
    "operation": "analyze_trends",
    "params": {
        "entity_id": "user_activity_score",
        "days": 30
    }
})

print(f"Growth rate: {trends['result']['trends']['growth_rate']:.2%}")
```

## API Reference

### Operations

#### `record_change`
Record a new data point for an entity.

**Parameters:**
- `entity_id` (str): Unique identifier for the entity
- `value` (number): Numeric value to record
- `metadata` (dict, optional): Additional context information

**Returns:**
```json
{
    "status": "success",
    "result": {
        "change_id": 123,
        "entity_id": "user_activity_score",
        "value": 85.5
    }
}
```

#### `analyze_trends`
Analyze trends for an entity over a specified time period.

**Parameters:**
- `entity_id` (str): Entity to analyze
- `days` (int): Number of days to include in analysis

**Returns:**
```json
{
    "status": "success",
    "result": {
        "trends": {
            "total_changes": 15,
            "growth_rate": 0.125,
            "trend_direction": "increasing",
            "average_value": 78.3,
            "volatility": 0.15
        }
    }
}
```

#### `detect_anomalies`
Identify unusual values that deviate from normal patterns.

**Parameters:**
- `entity_id` (str): Entity to check for anomalies
- `threshold` (float): Number of standard deviations for anomaly detection

**Returns:**
```json
{
    "status": "success",
    "result": {
        "anomalies": [
            {
                "change_id": 89,
                "value": 150.0,
                "deviation": 2.5,
                "timestamp": "2024-01-15T10:30:00"
            }
        ]
    }
}
```

#### `predict_trend`
Forecast future values based on historical trends.

**Parameters:**
- `entity_id` (str): Entity to predict
- `periods_ahead` (int): Number of future periods to predict

**Returns:**
```json
{
    "status": "success",
    "result": {
        "predictions": [
            {
                "period": 1,
                "predicted_value": 92.3,
                "confidence": 0.85
            }
        ]
    }
}
```

#### `get_evolution_summary`
Get comprehensive evolution summary for an entity.

**Parameters:**
- `entity_id` (str): Entity to summarize

**Returns:**
```json
{
    "status": "success",
    "result": {
        "entity_id": "user_activity_score",
        "total_changes": 20,
        "first_value": 60.0,
        "latest_value": 85.5,
        "total_change": 25.5,
        "change_percentage": 42.5,
        "volatility": 0.12
    }
}
```

#### `compare_entities`
Compare evolution patterns across multiple entities.

**Parameters:**
- `entity_ids` (list): List of entity IDs to compare
- `metric` (str): Comparison metric ("growth_rate", "average_value", etc.)

**Returns:**
```json
{
    "status": "success",
    "result": {
        "entities": [
            {
                "entity_id": "user_123",
                "value": 0.15
            }
        ],
        "metric": "growth_rate"
    }
}
```

#### `get_statistics`
Get system-wide evolution tracking statistics.

**Returns:**
```json
{
    "status": "success",
    "result": {
        "total_entities": 45,
        "total_changes": 1250,
        "average_changes_per_entity": 27.8,
        "most_active_entity": "system_performance",
        "tracking_period_days": 30
    }
}
```

## Use Cases

### System Performance Monitoring
```python
# Track server response times
tracker.process({
    "operation": "record_change",
    "params": {
        "entity_id": "web_server_response_time",
        "value": 120.5,
        "metadata": {"server": "prod-01", "endpoint": "/api/users"}
    }
})

# Detect performance anomalies
anomalies = tracker.process({
    "operation": "detect_anomalies",
    "params": {
        "entity_id": "web_server_response_time",
        "threshold": 2.0
    }
})
```

### User Behavior Analysis
```python
# Track user engagement scores
tracker.process({
    "operation": "record_change",
    "params": {
        "entity_id": "user_456_engagement",
        "value": 78.5,
        "metadata": {"session_duration": 1800, "actions": 15}
    }
})

# Analyze engagement trends
trends = tracker.process({
    "operation": "analyze_trends",
    "params": {
        "entity_id": "user_456_engagement",
        "days": 14
    }
})
```

### Business Metrics Evolution
```python
# Track key business indicators
metrics = ["conversion_rate", "customer_satisfaction", "revenue_per_user"]

for metric in metrics:
    tracker.process({
        "operation": "record_change",
        "params": {
            "entity_id": f"business_{metric}",
            "value": get_current_value(metric),
            "metadata": {"department": "analytics"}
        }
    })

# Compare business metrics
comparison = tracker.process({
    "operation": "compare_entities",
    "params": {
        "entity_ids": [f"business_{m}" for m in metrics],
        "metric": "growth_rate"
    }
})
```

## Configuration

```json
{
    "db_path": "evolution_tracker.db",
    "max_changes": 10000,
    "analysis_window_days": 30,
    "trend_threshold": 0.1,
    "debug": false
}
```

## Performance

- **Efficient Storage**: Optimized database schema for time-series data
- **Fast Queries**: Indexed lookups for trend analysis
- **Memory Management**: Handles large datasets efficiently
- **Scalability**: Supports thousands of entities and millions of data points

## Testing

```bash
python test_ai_03.py
```

The test suite includes:
- Change recording tests
- Trend analysis validation
- Anomaly detection accuracy
- Prediction algorithm tests
- Database performance tests

## Integration

The Evolution Tracker integrates with:

- **System Monitoring**: Track server and application metrics
- **User Analytics**: Monitor user behavior patterns
- **Business Intelligence**: Track KPIs and business metrics
- **Phoenix Modules**: Monitor module performance and health
- **Quality Assurance**: Track code quality and bug metrics

## Examples

### Tracking Code Quality Evolution
```python
# Record daily code quality metrics
quality_metrics = {
    "test_coverage": 85.2,
    "code_complexity": 3.4,
    "bug_density": 0.12,
    "documentation_ratio": 78.5
}

for metric, value in quality_metrics.items():
    tracker.process({
        "operation": "record_change",
        "params": {
            "entity_id": f"code_quality_{metric}",
            "value": value,
            "metadata": {"project": "phoenix_memory", "team": "core"}
        }
    })
```

### Performance Regression Detection
```python
# Detect performance regressions
for endpoint in ["api/search", "api/users", "api/analytics"]:
    anomalies = tracker.process({
        "operation": "detect_anomalies",
        "params": {
            "entity_id": f"endpoint_{endpoint.replace('/', '_')}_response_time",
            "threshold": 1.5
        }
    })
    
    if anomalies["result"]["anomalies"]:
        print(f"Performance regression detected in {endpoint}")
```

### Predictive Capacity Planning
```python
# Predict future resource needs
resources = ["cpu_usage", "memory_usage", "disk_usage", "network_bandwidth"]

for resource in resources:
    predictions = tracker.process({
        "operation": "predict_trend",
        "params": {
            "entity_id": f"system_{resource}",
            "periods_ahead": 30
        }
    })
    
    # Alert if any resource is predicted to exceed 80%
    for pred in predictions["result"]["predictions"]:
        if pred["predicted_value"] > 80:
            print(f"Resource {resource} predicted to exceed 80% in {pred['period']} periods")
```

## Troubleshooting

### Common Issues

1. **Insufficient Data Points**
   - Ensure at least 5-10 data points for meaningful trend analysis
   - Use shorter analysis windows for new entities

2. **Anomaly Detection Sensitivity**
   - Adjust threshold parameter (lower = more sensitive)
   - Consider entity-specific thresholds

3. **Prediction Accuracy**
   - More historical data improves prediction accuracy
   - Seasonal patterns may require specialized handling

## License

This module is part of the Phoenix Memory System and follows the same license terms.

## Version History

- **1.0.0**: Initial release with trend analysis, anomaly detection, and prediction capabilities