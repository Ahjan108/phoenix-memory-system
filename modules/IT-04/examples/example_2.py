#!/usr/bin/env python3
"""
IT-04 Example 2: Batch Documentation Processing
Demonstrates batch processing of multiple modules and projects.
"""

import tempfile
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from module import Module


def main():
    """Example 2: Batch documentation processing"""
    print("🚀 IT-04 Example 2: Batch Documentation Processing")
    print("=" * 60)
    
    # Initialize the module
    module = Module()
    print(f"✅ Module initialized: {module.name} v{module.version}")
    
    # Create a sample project structure with multiple modules
    print("\n📁 Creating sample project structure...")
    
    project_modules = {
        "data_processor.py": '''
"""Data processing utilities."""

class DataProcessor:
    """Process data efficiently."""
    
    def __init__(self, config=None):
        """Initialize processor."""
        self.config = config or {}
    
    def process(self, data):
        """Process input data."""
        return [item.upper() if isinstance(item, str) else item for item in data]
''',
        "api_client.py": '''
"""API client for external services."""

import requests
from typing import Dict, Any

class APIClient:
    """Client for REST API communication."""
    
    def __init__(self, base_url: str, api_key: str = None):
        """Initialize API client.
        
        Args:
            base_url: Base URL for the API
            api_key: Optional API key for authentication
        """
        self.base_url = base_url
        self.api_key = api_key
    
    def get(self, endpoint: str) -> Dict[str, Any]:
        """Make GET request to endpoint.
        
        Args:
            endpoint: API endpoint to call
            
        Returns:
            Response data as dictionary
        """
        url = f"{self.base_url}/{endpoint}"
        headers = {}
        if self.api_key:
            headers['Authorization'] = f"Bearer {self.api_key}"
        
        response = requests.get(url, headers=headers)
        return response.json()
''',
        "utils.py": '''
"""Utility functions."""

def format_date(date_str: str) -> str:
    """Format date string to standard format.
    
    Args:
        date_str: Input date string
        
    Returns:
        Formatted date string
    """
    return date_str.replace("/", "-")

def validate_email(email: str) -> bool:
    """Validate email address format.
    
    Args:
        email: Email address to validate
        
    Returns:
        True if valid, False otherwise
    """
    return "@" in email and "." in email.split("@")[1]

# Constants
DEFAULT_TIMEOUT = 30
MAX_RETRIES = 3
''',
        "config.py": '''
"""Configuration management."""

import json
from pathlib import Path

class Config:
    """Application configuration manager."""
    
    def __init__(self, config_file: str = "config.json"):
        """Load configuration from file."""
        self.config_file = config_file
        self.data = self.load_config()
    
    def load_config(self) -> dict:
        """Load configuration from JSON file."""
        try:
            with open(self.config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return self.get_defaults()
    
    def get_defaults(self) -> dict:
        """Get default configuration values."""
        return {
            "debug": False,
            "log_level": "INFO",
            "database_url": "sqlite:///app.db"
        }
'''
    }
    
    with tempfile.TemporaryDirectory() as project_dir:
        print(f"📁 Created project directory: {os.path.basename(project_dir)}")
        
        # Create the project files
        for filename, content in project_modules.items():
            file_path = os.path.join(project_dir, filename)
            with open(file_path, 'w') as f:
                f.write(content)
            print(f"📄 Created: {filename}")
        
        # Also create a README and requirements file
        readme_content = '''# Sample Project
        
This is a sample project for demonstrating documentation generation.

## Modules

- `data_processor`: Data processing utilities
- `api_client`: REST API client
- `utils`: Common utility functions
- `config`: Configuration management

## Usage

```python
from data_processor import DataProcessor
processor = DataProcessor()
result = processor.process(["hello", "world"])
```
'''
        
        with open(os.path.join(project_dir, 'README.md'), 'w') as f:
            f.write(readme_content)
        
        with open(os.path.join(project_dir, 'requirements.txt'), 'w') as f:
            f.write('requests>=2.25.0\n')
        
        print("\n" + "=" * 60)
        
        # Generate comprehensive documentation for the entire project
        print("🔍 Generating comprehensive project documentation...")
        result = module.process({
            "operation": "generate_full_docs",
            "params": {
                "project_path": project_dir,
                "include_readme": True,
                "include_examples": True,
                "output_formats": ["markdown", "html", "json"]
            }
        })
        
        if result["status"] == "success":
            docs = result["result"]
            
            print("✅ Comprehensive documentation generated!")
            print(f"📊 Project documentation summary:")
            print(f"   - Total modules: {docs['module_count']}")
            print(f"   - Total classes: {docs['class_count']}")
            print(f"   - Total functions: {docs['function_count']}")
            print(f"   - Documentation coverage: {docs['coverage_percentage']:.1f}%")
            print(f"   - Output formats: {', '.join(docs['formats_generated'])}")
            
            # Show module-by-module breakdown
            print(f"\n📋 Module breakdown:")
            for module_info in docs.get('modules', []):
                print(f"   📦 {module_info['name']}:")
                print(f"      Classes: {module_info['class_count']}")
                print(f"      Functions: {module_info['function_count']}")
                print(f"      Coverage: {module_info['doc_coverage']:.1f}%")
        
        # Generate API documentation in multiple formats
        print("\n📚 Generating API docs in multiple formats...")
        
        formats = ["markdown", "html", "json"]
        for format_type in formats:
            result = module.process({
                "operation": "generate_api_docs",
                "params": {
                    "source_path": project_dir,
                    "output_format": format_type,
                    "include_private": False,
                    "include_source_links": True
                }
            })
            
            if result["status"] == "success":
                docs = result["result"]
                print(f"   ✅ {format_type.upper()} format: {len(docs.get('classes', []))} classes, {len(docs.get('functions', []))} functions")
        
        # Extract and validate all code examples
        print("\n📝 Extracting and validating code examples...")
        result = module.process({
            "operation": "extract_examples",
            "params": {
                "source_path": project_dir,
                "example_types": ["docstring", "comments", "readme"],
                "validate_syntax": True
            }
        })
        
        if result["status"] == "success":
            examples = result["result"]
            print(f"✅ Found {len(examples)} code examples")
            
            example_types = {}
            for example in examples:
                ex_type = example.get('type', 'unknown')
                example_types[ex_type] = example_types.get(ex_type, 0) + 1
            
            for ex_type, count in example_types.items():
                print(f"   📝 {ex_type}: {count} examples")
            
            # Show validation results
            valid_examples = [ex for ex in examples if ex.get('is_valid', True)]
            print(f"   ✅ Valid examples: {len(valid_examples)}/{len(examples)}")
        
        # Generate integration documentation
        print("\n🔗 Generating integration documentation...")
        result = module.process({
            "operation": "generate_integration_docs",
            "params": {
                "modules": list(project_modules.keys()),
                "include_dependencies": True,
                "include_examples": True,
                "generate_diagrams": True
            }
        })
        
        if result["status"] == "success":
            integration_docs = result["result"]
            print("✅ Integration documentation generated!")
            print(f"   🔗 Dependencies mapped: {integration_docs['dependency_count']}")
            print(f"   📊 Diagrams generated: {integration_docs['diagram_count']}")
            print(f"   📖 Integration examples: {integration_docs['example_count']}")
        
        # Calculate comprehensive metrics
        print("\n📊 Calculating comprehensive project metrics...")
        result = module.process({
            "operation": "calculate_comprehensive_metrics",
            "params": {
                "project_path": project_dir,
                "include_complexity": True,
                "include_maintainability": True
            }
        })
        
        if result["status"] == "success":
            metrics = result["result"]
            print("✅ Comprehensive metrics calculated:")
            print(f"   📈 Overall documentation coverage: {metrics['doc_coverage']:.1f}%")
            print(f"   🔧 Code complexity score: {metrics['complexity_score']:.2f}")
            print(f"   🛠️ Maintainability index: {metrics['maintainability_index']:.2f}")
            print(f"   📏 Lines of code: {metrics['total_lines']}")
            print(f"   📝 Lines of documentation: {metrics['doc_lines']}")
            print(f"   🧪 Test coverage potential: {metrics['test_coverage_potential']:.1f}%")
        
        # Generate a final consolidated report
        print("\n📋 Generating consolidated documentation report...")
        result = module.process({
            "operation": "generate_report",
            "params": {
                "project_path": project_dir,
                "report_type": "comprehensive",
                "include_recommendations": True
            }
        })
        
        if result["status"] == "success":
            report = result["result"]
            print("✅ Consolidated report generated!")
            print(f"   📄 Report sections: {len(report.get('sections', []))}")
            print(f"   💡 Recommendations: {len(report.get('recommendations', []))}")
            print(f"   ⚠️ Issues identified: {len(report.get('issues', []))}")
            
            # Show top recommendations
            if report.get('recommendations'):
                print(f"   🎯 Top recommendations:")
                for i, rec in enumerate(report['recommendations'][:3], 1):
                    print(f"      {i}. {rec['title']}: {rec['description'][:60]}...")
    
    print("\n" + "=" * 60)
    print("✅ Example 2 completed successfully!")
    print("📚 Batch documentation processing demonstrated!")


if __name__ == "__main__":
    main()