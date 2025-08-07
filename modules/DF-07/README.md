# DF-07: Export System

Phoenix Memory System - Data Export and Format Conversion Module

## Overview

The DF-07 Export System module provides comprehensive data export capabilities for the Phoenix Memory System, supporting multiple output formats, filtered exports, batch operations, custom templates, and export scheduling.

## Features

- **Multiple Format Support**: Export to CSV, JSON, YAML, Markdown, and plain text
- **Filtered Exports**: Apply complex filters to export specific data subsets
- **Batch Export Operations**: Execute multiple export jobs efficiently
- **Custom Export Templates**: Use predefined or custom templates for formatting
- **Progress Tracking**: Monitor export progress with callback functions
- **Export Scheduling**: Schedule automated exports with flexible timing
- **Export History**: Track all export operations with detailed metadata
- **Validation**: Validate export configurations before execution

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```python
from df_07 import ExportSystem

# Initialize export system
export_system = ExportSystem("phoenix_memory.db")

# Export to CSV
result = export_system.export_data(
    table_name="memory_items",
    output_path="exports/memory_items.csv",
    format_type="csv"
)

# Export to JSON with filters
filters = {"session_id": "session_123"}
result = export_system.export_data(
    table_name="memory_items",
    output_path="exports/filtered_items.json",
    format_type="json",
    filters=filters
)

# Export to Markdown
result = export_system.export_data(
    table_name="rules",
    output_path="exports/rules.md",
    format_type="markdown"
)
```

### Advanced Filtering

```python
# Complex filters
filters = {
    "priority": {"gt": 5},           # priority > 5
    "category": {"equals": "coding"}, # category = "coding"
    "content": {"contains": "test"},  # content contains "test"
    "created_at": {"between": ["2023-01-01", "2023-12-31"]}
}

result = export_system.export_data(
    table_name="rules",
    output_path="exports/filtered_rules.csv",
    format_type="csv",
    filters=filters
)
```

### Batch Export

```python
# Multiple export jobs
export_jobs = [
    {
        "table_name": "memory_items",
        "output_path": "exports/memory_items.csv",
        "format_type": "csv"
    },
    {
        "table_name": "rules", 
        "output_path": "exports/rules.json",
        "format_type": "json",
        "filters": {"priority": {"gt": 7}}
    },
    {
        "table_name": "patterns",
        "output_path": "exports/patterns.md",
        "format_type": "markdown"
    }
]

batch_result = export_system.batch_export(export_jobs)
print(f"Completed {batch_result['successful_jobs']}/{batch_result['total_jobs']} exports")
```

### Progress Tracking

```python
def progress_callback(progress):
    percent = progress['percent']
    current = progress['current']
    total = progress['total']
    print(f"Export progress: {percent:.1f}% ({current}/{total})")

result = export_system.export_data(
    table_name="large_table",
    output_path="exports/large_export.csv",
    format_type="csv",
    progress_callback=progress_callback
)
```

### Module Interface

```python
from module import Module

# Initialize module
module = Module(config_path="export_config.json")

# Check health
health = module.health_check()
print(f"Status: {health['status']}")
print(f"Supported formats: {health['supported_formats']}")

# Export via module interface
result = module.process({
    "operation": "export_data",
    "params": {
        "table_name": "memory_items",
        "output_path": "exports/items.csv",
        "format_type": "csv",
        "filters": {"session_id": "session_123"}
    }
})

# Batch export
result = module.process({
    "operation": "batch_export",
    "params": {
        "export_jobs": export_jobs
    }
})

# Get export history
result = module.process({
    "operation": "get_export_history",
    "params": {}
})
```

## Configuration

Create a configuration file (`export_config.json`):

```json
{
    "db_path": "phoenix_memory.db",
    "default_export_path": "exports/",
    "export_options": {
        "csv": {
            "delimiter": ",",
            "headers": true,
            "encoding": "utf-8"
        },
        "json": {
            "indent": 2,
            "sort_keys": true,
            "ensure_ascii": false
        },
        "markdown": {
            "include_summary": true,
            "table_format": true
        }
    },
    "scheduling": {
        "enabled": true,
        "default_frequency": "daily",
        "default_time": "02:00"
    }
}
```

## API Reference

### ExportSystem Class

#### `__init__(db_path: str = "phoenix_memory.db")`
Initialize the export system with database path.

#### `export_data(table_name: str, output_path: str, format_type: str = "csv", filters: dict = None, template: str = None, progress_callback: callable = None) -> dict`
Export data from a table to the specified format.

#### `batch_export(export_jobs: list, progress_callback: callable = None) -> dict`
Execute multiple export jobs in batch.

#### `get_export_history() -> list`
Get history of all export operations.

#### `schedule_export(schedule_config: dict) -> dict`
Schedule periodic exports.

#### `get_supported_formats() -> list`
Get list of supported export formats.

#### `validate_export_config(config: dict) -> dict`
Validate export configuration.

### Module Class

#### `process(input_data: dict) -> dict`
Process export operations through the standard module interface.

**Supported Operations:**
- `export_data`: Export data from a table
- `batch_export`: Execute multiple exports
- `get_export_history`: Get export history
- `schedule_export`: Schedule automated exports
- `get_supported_formats`: Get supported formats
- `validate_export_config`: Validate configuration

## Export Formats

### CSV Export
- Configurable delimiter and quoting
- Optional headers
- UTF-8 encoding support

```python
result = export_system.export_data(
    table_name="data",
    output_path="data.csv",
    format_type="csv"
)
```

### JSON Export
- Pretty printing with configurable indentation
- Sort keys option
- Unicode support

```python
result = export_system.export_data(
    table_name="data",
    output_path="data.json",
    format_type="json"
)
```

### Markdown Export
- Table format with headers
- Summary metadata
- Escaped special characters

```python
result = export_system.export_data(
    table_name="data",
    output_path="data.md",
    format_type="markdown"
)
```

### Text Export
- Tab-delimited by default
- Configurable delimiter
- Plain text format

```python
result = export_system.export_data(
    table_name="data",
    output_path="data.txt",
    format_type="txt"
)
```

## Filtering Options

### Simple Filters
```python
filters = {
    "category": "coding",           # Exact match
    "priority": 8                   # Exact match
}
```

### Complex Filters
```python
filters = {
    "priority": {"gt": 5},          # Greater than
    "priority": {"lt": 10},         # Less than
    "content": {"contains": "test"}, # Contains substring
    "category": {"equals": "coding"}, # Explicit equality
    "date": {"between": ["2023-01-01", "2023-12-31"]}, # Range
    "tags": {"in": ["tag1", "tag2"]} # In list
}
```

## Export Scheduling

```python
# Daily exports
schedule_config = {
    "frequency": "daily",
    "export_config": {
        "table_name": "memory_items",
        "output_path": "daily_exports/items_{date}.csv",
        "format_type": "csv"
    }
}

# Weekly exports
schedule_config = {
    "frequency": "weekly",
    "export_config": {
        "table_name": "rules",
        "output_path": "weekly_exports/rules_{date}.json",
        "format_type": "json"
    }
}

result = export_system.schedule_export(schedule_config)
```

## Templates

### Predefined Templates
- `default_csv`: Standard CSV settings
- `default_json`: Pretty JSON with indentation
- `report_template`: Formatted report with summary

### Custom Templates
```python
custom_template = {
    "format": "markdown",
    "include_summary": True,
    "include_metadata": True,
    "table_format": True
}

result = export_system.export_data(
    table_name="data",
    output_path="report.md",
    format_type="markdown",
    template="custom_template"
)
```

## Error Handling

```python
try:
    result = export_system.export_data(
        table_name="invalid_table",
        output_path="output.csv",
        format_type="csv"
    )
    
    if not result["success"]:
        print(f"Export failed: {result['error']}")
        
except Exception as e:
    print(f"Export exception: {e}")
```

## Performance Considerations

- **Large Datasets**: Use progress callbacks for large exports
- **Batch Operations**: Group related exports for efficiency
- **Filtering**: Apply filters to reduce data volume
- **Format Choice**: Choose appropriate formats (CSV for spreadsheets, JSON for APIs)

## Testing

Run the test suite:

```bash
python test_df_07.py
```

The test suite includes:
- 28 comprehensive test cases
- Export format validation
- Filtering functionality
- Batch export testing
- Module interface testing
- Error handling verification

## Examples

See the `examples/` directory for working examples:

- `example_basic.py`: Basic export operations
- `example_advanced.py`: Advanced filtering and batch exports
- `example_integration.py`: Integration with Phoenix Memory System

## Integration

The DF-07 module integrates with other Phoenix Memory System modules:

- **DF-01**: Exports core database tables
- **DF-02**: Exports imported chat data
- **AI-01**: Exports AI analysis results
- **All Modules**: Provides system-wide export capabilities

## License

Part of the Phoenix Memory System project.