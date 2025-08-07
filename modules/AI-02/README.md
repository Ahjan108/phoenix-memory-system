# AI-02: Pattern Recognizer

## Overview

The Pattern Recognizer module provides advanced sequential pattern mining and detection capabilities for the Phoenix Memory System. It uses sophisticated algorithms to discover patterns in user behavior, system events, and data sequences.

## Features

- **Sequential Pattern Mining**: Discover frequent subsequences in ordered data
- **Frequency Analysis**: Analyze word frequency, character patterns, and regex detection
- **Temporal Pattern Detection**: Identify time-based patterns and burst periods
- **ML-based Detection**: Confidence scoring and pattern validation
- **Pattern Storage**: Persistent storage and retrieval of discovered patterns
- **Real-time Analysis**: Process streaming data for pattern recognition

## Installation

```bash
# Install dependencies (none required - uses Python standard library)
pip install -r requirements.txt
```

## Quick Start

```python
from module import Module

# Initialize the pattern recognizer
recognizer = Module()

# Mine sequential patterns
result = recognizer.process({
    "operation": "mine_patterns",
    "params": {
        "sequences": [
            ["login", "browse", "search", "view", "logout"],
            ["login", "browse", "purchase", "logout"],
            ["login", "search", "view", "purchase"]
        ],
        "min_support": 0.4
    }
})

print(f"Found {len(result['result']['patterns'])} patterns")
```

## API Reference

### Operations

#### `mine_patterns`
Mine sequential patterns from data sequences.

**Parameters:**
- `sequences` (list): List of sequences to analyze
- `min_support` (float): Minimum support threshold (default: 0.1)

**Returns:**
```json
{
    "status": "success",
    "result": {
        "patterns": [...],
        "total_patterns": 15,
        "min_support": 0.4
    }
}
```

#### `analyze_frequency`
Analyze frequency patterns in text data.

**Parameters:**
- `data` (list): List of text strings to analyze

**Returns:**
```json
{
    "status": "success", 
    "result": {
        "word_frequency": {...},
        "character_patterns": {...},
        "regex_patterns": {...},
        "vocabulary_richness": 0.75
    }
}
```

#### `detect_temporal`
Detect temporal patterns in timestamped data.

**Parameters:**
- `timestamped_data` (list): List of (timestamp, event) tuples

**Returns:**
```json
{
    "status": "success",
    "result": {
        "hourly_distribution": {...},
        "daily_distribution": {...},
        "burst_periods": [...],
        "average_interval": 300.5
    }
}
```

#### `get_patterns`
Retrieve stored patterns with filtering.

**Parameters:**
- `pattern_type` (str, optional): Filter by pattern type
- `min_confidence` (float): Minimum confidence threshold

#### `get_statistics`
Get comprehensive pattern mining statistics.

**Returns:**
```json
{
    "status": "success",
    "result": {
        "total_patterns": 150,
        "high_confidence_patterns": 45,
        "pattern_types": {...},
        "confidence_rate": 0.30
    }
}
```

## Pattern Types

### Sequential Patterns
- **single_item**: Individual frequent items
- **sequential_pair**: Two-item sequences
- **sequential_3**: Three-item sequences
- **sequential_4+**: Longer sequences

### Frequency Patterns
- **word_frequency**: Most common words
- **character_patterns**: Character trigrams
- **regex_patterns**: Structured patterns (emails, URLs, etc.)

### Temporal Patterns
- **hourly_distribution**: Activity by hour
- **daily_distribution**: Activity by day of week
- **burst_periods**: High-activity periods
- **intervals**: Time between events

## Examples

### Basic Pattern Mining
```python
sequences = [
    ["A", "B", "C"],
    ["A", "B", "D"], 
    ["A", "C", "D"]
]

result = recognizer.process({
    "operation": "mine_patterns",
    "params": {"sequences": sequences, "min_support": 0.5}
})
```

### Text Analysis
```python
text_data = [
    "user login successful",
    "user browse products", 
    "user logout"
]

result = recognizer.process({
    "operation": "analyze_frequency",
    "params": {"data": text_data}
})
```

### Temporal Analysis
```python
events = [
    ("2024-01-15T10:00:00", "login"),
    ("2024-01-15T10:05:00", "browse"),
    ("2024-01-15T10:10:00", "logout")
]

result = recognizer.process({
    "operation": "detect_temporal", 
    "params": {"timestamped_data": events}
})
```

## Configuration

```json
{
    "db_path": "pattern_recognition.db",
    "min_support": 0.1,
    "min_confidence": 0.5,
    "max_pattern_length": 5,
    "debug": false,
    "timeout": 30
}
```

## Performance

- **Memory Usage**: Optimized for large sequence datasets
- **Speed**: Efficient mining algorithms with O(n²) complexity
- **Storage**: SQLite database for pattern persistence
- **Scalability**: Handles thousands of sequences

## Testing

Run the test suite:

```bash
python test_ai_02.py
```

The test suite includes:
- Sequential pattern mining tests
- Frequency analysis tests  
- Temporal pattern detection tests
- Database operations tests
- Performance benchmarks

## Integration

The Pattern Recognizer integrates with:

- **Web Analytics**: User journey analysis
- **System Logs**: Error pattern detection
- **IoT Data**: Sensor pattern recognition
- **Communication**: Chat pattern analysis
- **Memory System**: Pattern-based memory enhancement

## Troubleshooting

### Common Issues

1. **Low Pattern Count**
   - Reduce min_support threshold
   - Increase sequence diversity
   - Check data quality

2. **Performance Issues**
   - Limit sequence length
   - Use sampling for large datasets
   - Optimize database indexes

3. **Memory Errors**
   - Process data in batches
   - Increase system memory
   - Use streaming processing

## License

This module is part of the Phoenix Memory System and follows the same license terms.

## Version History

- **1.0.0**: Initial release with sequential mining, frequency analysis, and temporal detection