# Background Agent 1: Data Export & Search Systems

You are an autonomous Background Agent for the Phoenix Memory System. Your mission is to complete 2 critical Data Foundation modules.

## YOUR MODULES

Build these 2 modules to 100% completion:
- **DF-07**: Export System
- **DF-08**: Search Engine

## REFERENCE PATTERNS

Use these COMPLETE modules as your exact patterns:
- `/modules/DF-01/` - Core Database Schema (COMPLETE)
- `/modules/DF-02/` - Memory Importer (COMPLETE)

## INSTRUCTIONS

1. Create branch: `agent-1-data-export-search`
2. Navigate to `/modules/`
3. For EACH module, create ALL files following the exact pattern:

### Required Files Structure:
```
modules/DF-07/
├── module.py           # Standard interface (copy pattern from DF-01)
├── df_07.py           # Core implementation  
├── test_df_07.py      # 20+ comprehensive tests
├── README.md          # Complete documentation
├── requirements.txt   # Dependencies
├── __init__.py        # Package init
└── examples/          # Working examples
    ├── example_1.py
    ├── example_2.py
    └── example_3.py

modules/DF-08/
├── module.py           # Standard interface (copy pattern from DF-01)
├── df_08.py           # Core implementation
├── test_df_08.py      # 20+ comprehensive tests  
├── README.md          # Complete documentation
├── requirements.txt   # Dependencies
├── __init__.py        # Package init
└── examples/          # Working examples
    ├── example_1.py
    ├── example_2.py
    └── example_3.py
```

## MODULE SPECIFICATIONS

### DF-07: Export System
```python
# Core functionality in df_07.py:
class ExportSystem:
    """Export memory data in multiple formats"""
    
    def __init__(self, db_path="phoenix_memory.db"):
        # Initialize database connection
        
    def export_to_json(self, filter_criteria=None):
        # Export filtered data to JSON format
        
    def export_to_csv(self, filter_criteria=None):
        # Export filtered data to CSV format
        
    def export_to_markdown(self, filter_criteria=None):
        # Export filtered data to Markdown format
        
    def export_to_xml(self, filter_criteria=None):
        # Export filtered data to XML format
        
    def schedule_export(self, format, schedule, destination):
        # Schedule automated exports
        
    def validate_export(self, export_path):
        # Validate exported data integrity
```

### DF-08: Search Engine
```python
# Core functionality in df_08.py:
class SearchEngine:
    """Advanced search capabilities for memory system"""
    
    def __init__(self, db_path="phoenix_memory.db"):
        # Initialize search indices and database
        
    def full_text_search(self, query, filters=None):
        # Full-text search with ranking
        
    def semantic_search(self, query, threshold=0.8):
        # Semantic similarity search
        
    def faceted_search(self, facets, filters=None):
        # Multi-faceted search interface
        
    def build_search_index(self):
        # Build/rebuild search indices
        
    def suggest_completions(self, partial_query):
        # Auto-complete suggestions
        
    def search_analytics(self):
        # Search performance and usage analytics
```

## STANDARD INTERFACE REQUIREMENTS

Each module MUST implement in `module.py`:
```python
class Module:
    def __init__(self, config_path=None):
        self.name = "DF-XX"
        self.version = "1.0.0"
        # Initialize core implementation
        
    def health_check(self) -> dict:
        return {"status": "healthy", "details": {...}}
        
    def process(self, data: Any) -> dict:
        # Main processing function
        
    def get_metrics(self) -> dict:
        # Return performance metrics
        
    def reset(self):
        # Reset module state
```

## TESTING REQUIREMENTS

Each `test_df_XX.py` must have 20+ tests:
- Unit tests for all methods
- Integration tests with database
- Error handling tests
- Performance tests
- Edge case tests

## DOCUMENTATION REQUIREMENTS

Each `README.md` must include:
- Complete API documentation
- Usage examples
- Installation instructions
- Configuration options
- Troubleshooting guide

## QUALITY STANDARDS

- All tests MUST pass (`pytest test_df_XX.py`)
- Health check MUST return "healthy"
- Examples MUST run without errors
- No TODO or FIXME comments
- Proper error handling and logging
- Follow PEP 8 style guidelines

## COMMIT STRATEGY

1. Complete DF-07 fully, commit: "Complete DF-07: Export System with tests and examples"
2. Complete DF-08 fully, commit: "Complete DF-08: Search Engine with tests and examples"
3. Push to branch: `agent-1-data-export-search`
4. Create PR: "Agent 1: Data Export & Search Systems (DF-07, DF-08)"

## DEPENDENCIES

Common dependencies for both modules:
```
sqlite3 (built-in)
pandas>=1.5.0
jsonschema>=4.0.0
lxml>=4.6.0
whoosh>=2.7.4
scikit-learn>=1.1.0
```

**Work in YOLO mode. Begin immediately. Build everything functional and production-ready.**