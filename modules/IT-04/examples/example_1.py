#!/usr/bin/env python3
"""
IT-04 Example 1: Basic Documentation Generation
Demonstrates basic API documentation generation functionality.
"""

import tempfile
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from module import Module


def main():
    """Example 1: Basic documentation generation"""
    print("🚀 IT-04 Example 1: Basic Documentation Generation")
    print("=" * 60)
    
    # Initialize the module
    module = Module()
    print(f"✅ Module initialized: {module.name} v{module.version}")
    
    # Check health
    health = module.health_check()
    print(f"✅ Health status: {health['status']}")
    
    # Create a sample Python module for documentation
    print("\n📝 Creating sample code for documentation...")
    
    sample_code = '''#!/usr/bin/env python3
"""
Sample Module for Documentation
This module demonstrates various Python constructs for documentation generation.
"""

import json
from typing import List, Dict, Optional


class DataProcessor:
    """A class for processing data with various methods.
    
    This class provides methods for data validation, transformation,
    and analysis. It supports multiple data formats and operations.
    
    Attributes:
        name (str): The name of the processor
        version (str): The version of the processor
        config (dict): Configuration options
    """
    
    def __init__(self, name: str, config: Optional[Dict] = None):
        """Initialize the DataProcessor.
        
        Args:
            name (str): The name of this processor instance
            config (Optional[Dict]): Configuration dictionary
        """
        self.name = name
        self.version = "1.0.0"
        self.config = config or {}
    
    def process_data(self, data: List[Dict]) -> List[Dict]:
        """Process a list of data dictionaries.
        
        This method validates and transforms input data according to
        the configured processing rules.
        
        Args:
            data (List[Dict]): List of data dictionaries to process
            
        Returns:
            List[Dict]: Processed data dictionaries
            
        Raises:
            ValueError: If data is invalid
            TypeError: If data is not the expected type
            
        Example:
            >>> processor = DataProcessor("test")
            >>> data = [{"id": 1, "value": "test"}]
            >>> result = processor.process_data(data)
            >>> print(len(result))
            1
        """
        if not isinstance(data, list):
            raise TypeError("Data must be a list")
        
        processed = []
        for item in data:
            if not isinstance(item, dict):
                raise ValueError(f"Item must be a dict, got {type(item)}")
            
            # Add processing timestamp
            processed_item = item.copy()
            processed_item['processed_at'] = "2023-12-25T10:30:00Z"
            processed_item['processor'] = self.name
            processed.append(processed_item)
        
        return processed
    
    def validate_data(self, data: Dict) -> bool:
        """Validate a single data dictionary.
        
        Args:
            data (Dict): Data dictionary to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        required_fields = ['id', 'value']
        return all(field in data for field in required_fields)
    
    def get_stats(self) -> Dict[str, int]:
        """Get processing statistics.
        
        Returns:
            Dict[str, int]: Dictionary containing processing statistics
        """
        return {
            'processed_count': 0,
            'error_count': 0,
            'validation_failures': 0
        }


def create_processor(name: str = "default") -> DataProcessor:
    """Create a new DataProcessor instance.
    
    This is a convenience function for creating processor instances
    with default configuration.
    
    Args:
        name (str): Name for the processor instance
        
    Returns:
        DataProcessor: A new processor instance
        
    Example:
        >>> processor = create_processor("my_processor")
        >>> print(processor.name)
        my_processor
    """
    return DataProcessor(name)


def process_file(file_path: str) -> Dict:
    """Process data from a JSON file.
    
    Args:
        file_path (str): Path to the JSON file
        
    Returns:
        Dict: Processing results
        
    Raises:
        FileNotFoundError: If file doesn't exist
        json.JSONDecodeError: If file contains invalid JSON
    """
    with open(file_path, 'r') as f:
        data = json.load(f)
    
    processor = create_processor("file_processor")
    
    if isinstance(data, list):
        processed = processor.process_data(data)
    else:
        processed = [processor.process_data([data])[0]]
    
    return {
        'original_count': len(data) if isinstance(data, list) else 1,
        'processed_count': len(processed),
        'processor': processor.name
    }


# Constants and configuration
DEFAULT_CONFIG = {
    'max_items': 1000,
    'timeout': 30,
    'validate_input': True
}

VERSION = "1.0.0"
AUTHOR = "Phoenix Memory System"
'''
    
    # Create temporary file with the sample code
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(sample_code)
        sample_file = f.name
    
    try:
        print(f"📁 Created sample code file: {os.path.basename(sample_file)}")
        print(f"📄 Code includes: classes, functions, type hints, docstrings")
        
        # Generate API documentation
        print("\n🔍 Generating API documentation...")
        result = module.process({
            "operation": "generate_api_docs",
            "params": {
                "source_path": os.path.dirname(sample_file),
                "output_format": "markdown"
            }
        })
        
        if result["status"] == "success":
            docs = result["result"]
            
            print("✅ API documentation generated successfully!")
            print(f"📊 Documentation summary:")
            print(f"   - Classes found: {len(docs.get('classes', []))}")
            print(f"   - Functions found: {len(docs.get('functions', []))}")
            print(f"   - Constants found: {len(docs.get('constants', []))}")
            
            # Show class documentation
            if docs.get('classes'):
                class_info = docs['classes'][0]
                print(f"\n📋 Sample class documentation:")
                print(f"   Class: {class_info['name']}")
                print(f"   Description: {class_info['description'][:100]}...")
                print(f"   Methods: {len(class_info.get('methods', []))}")
                print(f"   Attributes: {len(class_info.get('attributes', []))}")
            
            # Show function documentation
            if docs.get('functions'):
                func_info = docs['functions'][0]
                print(f"\n🔧 Sample function documentation:")
                print(f"   Function: {func_info['name']}")
                print(f"   Description: {func_info['description'][:100]}...")
                print(f"   Parameters: {len(func_info.get('parameters', []))}")
                print(f"   Return type: {func_info.get('return_type', 'Not specified')}")
        
        # Extract code examples
        print("\n📝 Extracting code examples...")
        result = module.process({
            "operation": "extract_examples",
            "params": {"source_path": os.path.dirname(sample_file)}
        })
        
        if result["status"] == "success":
            examples = result["result"]
            print(f"✅ Found {len(examples)} code examples")
            
            for i, example in enumerate(examples[:3], 1):  # Show first 3
                print(f"   Example {i}: {example['title']}")
                print(f"      Type: {example['type']}")
                print(f"      Lines: {example['line_count']}")
        
        # Calculate documentation metrics
        print("\n📊 Calculating documentation metrics...")
        result = module.process({
            "operation": "calculate_metrics",
            "params": {"source_path": os.path.dirname(sample_file)}
        })
        
        if result["status"] == "success":
            metrics = result["result"]
            print(f"✅ Documentation metrics calculated:")
            print(f"   📈 Documentation coverage: {metrics['documentation_coverage']:.1f}%")
            print(f"   🔧 Total functions: {metrics['total_functions']}")
            print(f"   📝 Documented functions: {metrics['documented_functions']}")
            print(f"   📋 Total classes: {metrics['total_classes']}")
            print(f"   📚 Documented classes: {metrics['documented_classes']}")
        
        # Validate the generated documentation
        print("\n🔍 Validating generated documentation...")
        
        # Create a temporary docs directory
        with tempfile.TemporaryDirectory() as docs_dir:
            # Write some sample documentation
            doc_file = os.path.join(docs_dir, 'api.md')
            with open(doc_file, 'w') as f:
                f.write("# API Documentation\n\nThis is valid documentation.")
            
            result = module.process({
                "operation": "validate_docs",
                "params": {"docs_path": docs_dir}
            })
            
            if result["status"] == "success":
                validation = result["result"]
                print(f"✅ Documentation validation:")
                print(f"   Valid: {validation['is_valid']}")
                print(f"   Files checked: {validation['files_checked']}")
                print(f"   Errors: {len(validation['errors'])}")
                print(f"   Warnings: {len(validation['warnings'])}")
        
        # Generate user guide
        print("\n📖 Generating user guide...")
        result = module.process({
            "operation": "generate_user_guide",
            "params": {"template_type": "basic"}
        })
        
        if result["status"] == "success":
            guide = result["result"]
            print(f"✅ User guide generated:")
            print(f"   Sections: {len(guide.get('sections', []))}")
            print(f"   Pages: {guide.get('page_count', 0)}")
            print(f"   Format: {guide.get('format', 'markdown')}")
    
    finally:
        # Clean up
        os.unlink(sample_file)
        print(f"\n🧹 Cleaned up temporary files")
    
    print("\n" + "=" * 60)
    print("✅ Example 1 completed successfully!")
    print("📚 Documentation generation workflow demonstrated!")


if __name__ == "__main__":
    main()