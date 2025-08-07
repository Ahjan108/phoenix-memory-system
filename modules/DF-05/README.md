# DF-05: Data Validator

Phoenix Memory System - Data Validation and Integrity Module

## Overview

The DF-05 Data Validator module provides comprehensive data validation capabilities for the Phoenix Memory System, including schema validation, data integrity checks, auto-fixing of common issues, and detailed validation reporting.

## Features

- **Schema Validation**: Validate data against predefined schemas
- **Data Integrity Checks**: Ensure referential integrity and data consistency
- **Auto-Fix Common Issues**: Automatically fix common data problems
- **Validation Reports**: Generate detailed validation reports
- **Batch Validation**: Support for validating large datasets
- **Custom Validation Rules**: Add custom validation logic
- **Performance Optimized**: Efficient validation for large datasets

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```python
from df_05 import DataValidator

# Initialize validator
validator = DataValidator("phoenix_memory.db")

# Validate entire database
result = validator.validate_database()
print(f"Valid items: {result['valid_items']}/{result['total_items']}")

# Generate report
report = validator.generate_validation_report(result)
print(report)
```

### Advanced Usage

```python
# Validate with auto-fix
result = validator.validate_database(auto_fix=True)
print(f"Fixed items: {result['fixed_items']}")

# Validate specific table
table_result = validator.validate_table("memory_items")

# Add custom validation rules
custom_rules = {
    "memory_items": {
        "content_min_length": 10,
        "session_id_format": "session_.*"
    }
}
validator.add_custom_validation_rules(custom_rules)

# Batch validate items
items = [
    {"content": "Valid content", "timestamp": "2023-01-01T10:00:00Z"},
    {"content": "", "timestamp": "invalid"}
]
results = validator.batch_validate(items, "memory_items")
```

## API Reference

### DataValidator Class

#### Methods

- `validate_database(auto_fix=False)`: Validate entire database
- `validate_table(table_name, auto_fix=False)`: Validate specific table
- `validate_single_item(item, table_name)`: Validate single item
- `fix_common_issues(item, table_name)`: Fix common data issues
- `generate_validation_report(results)`: Generate validation report
- `get_validation_statistics()`: Get validation statistics
- `add_custom_validation_rules(rules)`: Add custom validation rules
- `batch_validate(items, table_name)`: Validate multiple items
- `run_integrity_checks()`: Run data integrity checks
- `export_validation_results(results, format)`: Export results

#### Configuration

The validator supports the following configuration options:

- `db_path`: Path to the database file
- `validation_schema`: Custom validation schema
- `auto_fix_enabled`: Enable automatic fixing of issues
- `max_batch_size`: Maximum batch size for validation
- `cache_results`: Enable validation result caching

## Validation Schema

The module uses a comprehensive validation schema:

```python
{
    "memory_items": {
        "required_fields": ["content", "timestamp", "session_id"],
        "field_types": {
            "content": str,
            "timestamp": str,
            "session_id": str,
            "metadata": str
        },
        "constraints": {
            "content": {"min_length": 1, "max_length": 10000},
            "timestamp": {"format": "iso8601"},
            "session_id": {"pattern": "^[a-zA-Z0-9_-]+$"}
        }
    },
    "rules": {
        "required_fields": ["name", "condition", "action"],
        "field_types": {
            "name": str,
            "condition": str,
            "action": str,
            "priority": int
        }
    }
}
```

## Error Handling

The validator provides comprehensive error handling:

- **ValidationError**: Raised for validation failures
- **SchemaError**: Raised for schema validation issues
- **DatabaseError**: Raised for database connection issues
- **FixError**: Raised when auto-fix operations fail

## Performance

The validator is optimized for performance:

- **Batch Processing**: Validates items in batches for efficiency
- **Caching**: Caches validation results to avoid redundant checks
- **Indexing**: Uses database indexes for fast lookups
- **Memory Management**: Efficient memory usage for large datasets

## Testing

Run the test suite:

```bash
python -m pytest test_df_05.py -v
```

## Examples

See the `examples/` directory for working examples:

- `example_basic.py`: Basic validation usage
- `example_advanced.py`: Advanced validation features
- `example_integration.py`: Integration with other modules

## Integration

The DF-05 module integrates with other Phoenix Memory System modules:

- **DF-01**: Uses core database schema
- **DF-02**: Validates imported chat data
- **DF-03**: Validates JSON chat imports
- **AI-01**: Validates pattern detection results

## License

Part of the Phoenix Memory System project.