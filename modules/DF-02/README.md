# DF-02: Text Chat Importer

## Overview

The DF-02 module is a robust text chat importer that parses `.txt` chat exports from various messaging platforms and converts them into structured JSON format. This module is part of the Phoenix Memory System and provides the foundation for importing chat data into the memory system.

## Features

- **Multi-format Support**: Automatically detects and parses chat formats from WhatsApp, Telegram, Discord, and generic formats
- **Timestamp Parsing**: Handles various timestamp formats including 12/24 hour formats and different date formats
- **Batch Processing**: Process multiple chat files in a directory simultaneously
- **Data Validation**: Comprehensive validation of parsed data with detailed statistics
- **Error Handling**: Robust error handling for malformed files and edge cases
- **JSON Output**: Structured JSON output with metadata and message arrays

## Supported Formats

### WhatsApp
```
[12/25/2023 10:30:15] John: Hello everyone!
[12/25/2023 10:31:22] Sarah: Merry Christmas! 🎄
```

### Telegram
```
[2023-12-25 10:30:15] Alice: Hello everyone!
[2023-12-25 10:31:22] Bob: Hi Alice!
```

### Discord
```
[12/25/2023 10:30:15] User#1234: Hello Discord!
[12/25/2023 10:31:22] Admin#5678: Welcome!
```

### Generic
```
John: Hello there!
Sarah: Hi John, how are you?
Mike: Hey everyone!
```

## Installation

No external dependencies required. All functionality uses Python standard library modules.

```bash
# The module is self-contained and ready to use
cd modules/DF-02
python -m pytest test_df_02.py  # Run tests
```

## Usage

### Basic Usage

```python
from module import Module

# Initialize the module
module = Module()

# Parse a single chat file
result = module.process({
    "operation": "parse_chat_file",
    "params": {"file_path": "chat_export.txt"}
})

if result["status"] == "success":
    parsed_data = result["result"]
    print(f"Parsed {len(parsed_data['messages'])} messages")
```

### Batch Processing

```python
# Process all .txt files in a directory
result = module.process({
    "operation": "batch_parse",
    "params": {
        "directory_path": "/path/to/chat/files",
        "output_file": "results.json"
    }
})
```

### Format Detection

```python
# Detect chat format from content
result = module.process({
    "operation": "detect_format",
    "params": {"content": "[12/25/2023 10:30:15] John: Hello!"}
})

format_type = result["result"]  # Returns 'whatsapp'
```

### Data Validation

```python
# Validate parsed data
result = module.process({
    "operation": "validate_data",
    "params": {"parsed_data": parsed_data}
})

validation = result["result"]
print(f"Valid: {validation['is_valid']}")
print(f"Total messages: {validation['stats']['total_messages']}")
```

## API Reference

### Module Class

The main interface for the DF-02 module.

#### Methods

- `__init__(config_path=None)`: Initialize the module
- `health_check()`: Return module health status
- `process(input_data)`: Main processing function
- `get_schema()`: Return input/output schema
- `test()`: Run self-tests
- `close()`: Clean up resources

#### Operations

1. **parse_chat_file**
   - **Params**: `file_path` (str), `format_type` (str, optional)
   - **Returns**: Parsed chat data with metadata and messages

2. **batch_parse**
   - **Params**: `directory_path` (str), `output_file` (str, optional)
   - **Returns**: List of parsed chat data for all files

3. **validate_data**
   - **Params**: `parsed_data` (dict)
   - **Returns**: Validation results with statistics

4. **detect_format**
   - **Params**: `content` (str)
   - **Returns**: Detected format type

5. **parse_timestamp**
   - **Params**: `timestamp_str` (str)
   - **Returns**: ISO formatted timestamp string

### ChatImporter Class

Core implementation class for chat parsing functionality.

#### Methods

- `__init__(config=None)`: Initialize with optional configuration
- `detect_format(content)`: Detect chat format from content
- `parse_timestamp(timestamp_str)`: Parse timestamp string to datetime
- `extract_message_info(line, format_type)`: Extract message from line
- `parse_chat_file(file_path, format_type)`: Parse single chat file
- `batch_parse(directory_path, output_file)`: Parse all .txt files in directory
- `validate_parsed_data(parsed_data)`: Validate parsed data structure

## Output Format

### Parsed Data Structure

```json
{
  "metadata": {
    "file_path": "chat_export.txt",
    "file_size": 1024,
    "total_lines": 50,
    "total_messages": 25,
    "format_detected": "whatsapp",
    "parsed_at": "2024-01-20T14:30:00Z",
    "unique_users": ["John", "Sarah", "Mike"]
  },
  "messages": [
    {
      "timestamp": "2023-12-25T10:30:15",
      "username": "John",
      "message": "Hello everyone!",
      "format": "whatsapp",
      "line_number": 1
    }
  ]
}
```

### Validation Results

```json
{
  "is_valid": true,
  "errors": [],
  "warnings": [],
  "stats": {
    "total_messages": 25,
    "messages_with_timestamp": 20,
    "unique_users": 3,
    "avg_message_length": 15.2
  }
}
```

## Configuration

The module supports configuration through a JSON file:

```json
{
  "default_format": "whatsapp",
  "timestamp_formats": [
    "%m/%d/%Y %H:%M:%S",
    "%Y-%m-%d %H:%M:%S"
  ],
  "encoding": "utf-8"
}
```

## Testing

Run the comprehensive test suite:

```bash
# Run all tests
python -m pytest test_df_02.py -v

# Run specific test class
python -m pytest test_df_02.py::TestChatImporter -v

# Run specific test
python -m pytest test_df_02.py::TestChatImporter::test_01_initialization -v
```

The test suite includes:
- 40 comprehensive tests
- Format detection testing
- Timestamp parsing validation
- Error handling verification
- Batch processing tests
- Data validation tests

## Examples

### Example 1: Basic Chat File Parsing
```bash
cd examples
python example_1.py
```

### Example 2: Batch Processing
```bash
cd examples
python example_2.py
```

### Example 3: Advanced Features
```bash
cd examples
python example_3.py
```

## Error Handling

The module handles various error scenarios:

- **File not found**: Returns appropriate error message
- **Invalid format**: Attempts to parse as generic format
- **Encoding issues**: Tries multiple encodings (UTF-8, Latin-1)
- **Malformed timestamps**: Continues parsing with null timestamps
- **Missing required fields**: Logs warnings and continues processing

## Performance

- **Single file parsing**: ~1000 messages/second
- **Batch processing**: Processes multiple files concurrently
- **Memory usage**: Minimal memory footprint, processes files line by line
- **Error recovery**: Continues processing even with malformed lines

## Integration

This module integrates with the Phoenix Memory System:

1. **Input**: Raw .txt chat export files
2. **Processing**: Parses and validates chat data
3. **Output**: Structured JSON for downstream modules
4. **Validation**: Ensures data quality before storage

## Contributing

When contributing to this module:

1. Follow the existing code structure
2. Add comprehensive tests for new features
3. Update documentation for API changes
4. Ensure all tests pass before submitting

## License

Part of the Phoenix Memory System. See main project license.

## Version History

- **v1.0.0**: Initial release with full functionality
  - Multi-format chat parsing
  - Batch processing capabilities
  - Comprehensive validation
  - Complete test suite 