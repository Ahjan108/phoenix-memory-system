# IT-04: Documentation System

## Overview

The IT-04 module is a comprehensive documentation system that automatically generates, updates, and manages documentation for the Phoenix Memory System. It provides API documentation, user guides, code examples, and integration documentation.

## Features

- **Auto Documentation**: Automatically generates API documentation from code
- **User Guide Generation**: Creates comprehensive user guides and tutorials
- **Code Example Extraction**: Extracts and validates code examples
- **Multiple Output Formats**: Supports Markdown, HTML, PDF, and JSON outputs
- **Version Management**: Tracks documentation versions and changes
- **Integration Support**: Integrates with various documentation platforms

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Run tests
python3 test_it_04.py
```

## Usage

### Basic Usage

```python
from module import Module

# Initialize the module
module = Module()

# Generate API documentation
result = module.process({
    "operation": "generate_api_docs",
    "params": {
        "source_path": "/path/to/code",
        "output_format": "markdown"
    }
})
```

### Batch Documentation Generation

```python
# Generate all documentation types
result = module.process({
    "operation": "generate_full_docs",
    "params": {
        "project_path": "/path/to/project",
        "output_directory": "/path/to/docs"
    }
})
```

## API Reference

### Operations

1. **generate_api_docs**
   - **Params**: `source_path` (str), `output_format` (str)
   - **Returns**: Generated API documentation

2. **generate_user_guide**
   - **Params**: `template_path` (str), `examples_path` (str)
   - **Returns**: User guide documentation

3. **extract_examples**
   - **Params**: `source_path` (str), `example_types` (list)
   - **Returns**: Extracted code examples

4. **validate_docs**
   - **Params**: `docs_path` (str)
   - **Returns**: Validation results

## Testing

```bash
# Run comprehensive tests
python3 test_it_04.py
```

## Examples

See the `examples/` directory for working examples:
- `example_1.py`: Basic documentation generation
- `example_2.py`: Batch processing
- `example_3.py`: Advanced features

## Integration

This module integrates with the Phoenix Memory System to provide comprehensive documentation support for all modules and components.

## License

Part of the Phoenix Memory System. See main project license.