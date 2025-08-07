# AI-01 Conflict Detector Module

## Overview

The AI-01 Conflict Detector is a sophisticated NLP-based module for the Phoenix Memory System that identifies contradictions and conflicts between rules using advanced semantic analysis. This module provides intelligent conflict detection with severity scoring and detailed explanations.

## Features

### 🔍 Core Capabilities
- **Semantic Similarity Analysis**: Advanced text similarity using Jaccard and spaCy-based analysis
- **Logical Contradiction Detection**: Identifies logical opposites (must/must not, always/never, etc.)
- **Semantic Contradiction Detection**: Detects opposing actions (increase/decrease, add/remove, etc.)
- **Structural Contradiction Detection**: Analyzes conflicting requirements and conditions
- **Severity Scoring System**: Weighted scoring based on multiple conflict types
- **Detailed Explanations**: Human-readable conflict explanations with evidence

### 🚀 Performance Features
- **Configurable Thresholds**: Adjustable similarity and conflict detection thresholds
- **Batch Processing**: Efficient processing of large rule sets
- **Memory Optimized**: Handles large datasets with minimal memory usage
- **Error Handling**: Robust error handling with graceful degradation

### 🛠️ Technical Features
- **NLP Integration**: Uses NLTK and spaCy for advanced text processing
- **Modular Design**: Clean separation of concerns with standard interface
- **Comprehensive Testing**: 20+ test cases covering all functionality
- **Documentation**: Complete API documentation and usage examples

## Installation

### Prerequisites
- Python 3.8+
- NLTK data packages
- spaCy English model (optional, for enhanced NLP)

### Dependencies
```bash
pip install -r requirements.txt
```

### NLTK Data Setup
```python
import nltk
nltk.download('punkt')
nltk.download('stopwords')
nltk.download('wordnet')
```

### spaCy Model Setup (Optional)
```bash
python -m spacy download en_core_web_sm
```

## Quick Start

### Basic Usage

```python
from module import Module

# Initialize the module
module = Module()

# Define rules with potential conflicts
rules = [
    {'id': '1', 'text': 'Users must always enable notifications', 'category': 'security'},
    {'id': '2', 'text': 'Users should never enable notifications', 'category': 'privacy'},
    {'id': '3', 'text': 'System must increase memory usage', 'category': 'performance'},
    {'id': '4', 'text': 'System should decrease memory usage', 'category': 'efficiency'}
]

# Detect conflicts
result = module.process({
    'operation': 'detect_conflicts',
    'params': {'rules': rules}
})

if result['status'] == 'success':
    conflicts = result['result']
    print(f"Found {len(conflicts)} conflicts")
    
    for conflict in conflicts:
        print(f"Conflict: {conflict['rule1_text']} vs {conflict['rule2_text']}")
        print(f"Severity: {conflict['severity']:.3f}")
        print(f"Explanation: {conflict['explanation']}")
```

### Advanced Usage

```python
# Custom configuration
config = {
    'similarity_threshold': 0.6,
    'conflict_threshold': 0.7,
    'severity_weights': {
        'semantic': 0.4,
        'logical': 0.3,
        'structural': 0.2,
        'temporal': 0.1
    }
}

module = Module()
module.detector.config.update(config)

# Analyze specific rule pair
result = module.process({
    'operation': 'analyze_rule_pair',
    'params': {
        'rule1': {'id': '1', 'text': 'Must enable security'},
        'rule2': {'id': '2', 'text': 'Should disable security'}
    }
})
```

## API Reference

### Module Class

#### `__init__(config_path=None)`
Initialize the AI-01 module with optional configuration file.

**Parameters:**
- `config_path` (str, optional): Path to JSON configuration file

#### `health_check()`
Return module health status and statistics.

**Returns:**
```json
{
    "status": "healthy",
    "module": "AI-01",
    "version": "1.0.0",
    "detector_status": "ready",
    "detection_stats": {...}
}
```

#### `process(input_data)`
Main processing function for conflict detection operations.

**Parameters:**
- `input_data` (dict): Operation specification with parameters

**Supported Operations:**
- `detect_conflicts`: Analyze rule set for conflicts
- `analyze_rule_pair`: Analyze specific rule pair
- `calculate_similarity`: Calculate similarity between texts
- `get_detection_stats`: Get detection statistics
- `generate_test_rules`: Generate test rules

#### `test()`
Run comprehensive self-tests.

**Returns:**
```json
{
    "passed": 20,
    "failed": 0
}
```

### ConflictDetector Class

#### `__init__(config=None)`
Initialize conflict detector with configuration.

**Parameters:**
- `config` (dict, optional): Configuration dictionary

#### `detect_conflicts(rules)`
Detect conflicts in a list of rules.

**Parameters:**
- `rules` (list): List of rule dictionaries

**Returns:**
- List of conflict dictionaries with details

#### `_analyze_rule_pair(rule1, rule2)`
Analyze a specific pair of rules for conflicts.

**Parameters:**
- `rule1` (dict): First rule
- `rule2` (dict): Second rule

**Returns:**
- Conflict dictionary if detected, None otherwise

## Configuration

### Default Configuration
```json
{
    "similarity_threshold": 0.7,
    "conflict_threshold": 0.8,
    "severity_weights": {
        "semantic": 0.4,
        "logical": 0.3,
        "structural": 0.2,
        "temporal": 0.1
    }
}
```

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `similarity_threshold` | float | 0.7 | Minimum similarity for rule comparison |
| `conflict_threshold` | float | 0.8 | Minimum conflict score for detection |
| `severity_weights` | dict | {...} | Weights for different conflict types |

## Conflict Types

### Logical Contradictions
Detects logical opposites:
- `must` vs `must not`
- `always` vs `never`
- `should` vs `should not`
- `required` vs `forbidden`

### Semantic Contradictions
Detects opposing actions:
- `increase` vs `decrease`
- `add` vs `remove`
- `create` vs `delete`
- `enable` vs `disable`

### Structural Contradictions
Detects conflicting requirements:
- Different requirement levels for same subject
- Conflicting conditions or constraints
- Incompatible structural patterns

## Output Format

### Conflict Object
```json
{
    "rule1_id": "rule_1",
    "rule2_id": "rule_2",
    "rule1_text": "Users must always enable notifications",
    "rule2_text": "Users should never enable notifications",
    "similarity": 0.85,
    "conflict_score": 0.92,
    "severity": 0.92,
    "logical_conflicts": [...],
    "semantic_conflicts": [...],
    "structural_conflicts": [...],
    "explanation": "Logical contradictions: must vs must not",
    "detected_at": "2024-01-20T15:45:00Z"
}
```

## Testing

### Run All Tests
```bash
python test_ai_01.py
```

### Run Specific Test Categories
```bash
# Test conflict detector functionality
python -m unittest test_ai_01.TestConflictDetector

# Test module interface
python -m unittest test_ai_01.TestModule

# Test integration scenarios
python -m unittest test_ai_01.TestIntegration
```

### Test Coverage
The module includes 20+ comprehensive test cases covering:
- Basic functionality
- Edge cases
- Error handling
- Performance scenarios
- Integration workflows

## Examples

### Example 1: Basic Conflict Detection
```bash
python examples/example_1.py
```
Demonstrates basic conflict detection with known conflicting rules.

### Example 2: Advanced Analysis
```bash
python examples/example_2.py
```
Shows different types of contradictions and advanced analysis features.

### Example 3: Performance Testing
```bash
python examples/example_3.py
```
Tests performance with various rule set sizes and edge cases.

## Performance

### Benchmarks
- **Small Rule Sets (10-50 rules)**: < 1 second
- **Medium Rule Sets (100-500 rules)**: 1-5 seconds
- **Large Rule Sets (1000+ rules)**: 5-30 seconds

### Optimization Tips
1. Use appropriate similarity thresholds
2. Batch process large rule sets
3. Enable spaCy for enhanced NLP (if available)
4. Configure severity weights based on use case

## Troubleshooting

### Common Issues

#### NLTK Data Not Found
```python
import nltk
nltk.download('punkt')
nltk.download('stopwords')
nltk.download('wordnet')
```

#### spaCy Model Not Available
The module will automatically fall back to basic NLTK processing if spaCy is not available.

#### Low Conflict Detection Rate
- Lower the `similarity_threshold`
- Lower the `conflict_threshold`
- Check rule text quality and formatting

#### High False Positive Rate
- Increase the `similarity_threshold`
- Increase the `conflict_threshold`
- Review and adjust severity weights

## Contributing

### Development Setup
1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Install development dependencies: `pip install pytest coverage`
4. Run tests: `python -m pytest test_ai_01.py`

### Code Style
- Follow PEP 8 guidelines
- Add type hints for all functions
- Include comprehensive docstrings
- Write tests for new features

## License

This module is part of the Phoenix Memory System and follows the same licensing terms.

## Version History

### v1.0.0 (2024-01-20)
- Initial release
- Core conflict detection functionality
- NLP integration with NLTK and spaCy
- Comprehensive test suite
- Three working examples
- Complete documentation

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the test cases for usage examples
3. Run the examples to verify functionality
4. Check the logs for detailed error information

---

**AI-01 Conflict Detector** - Intelligent rule conflict detection for the Phoenix Memory System 