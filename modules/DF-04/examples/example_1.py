#!/usr/bin/env python3
"""
DF-04 Example 1: Basic Markdown Import
Phoenix Memory System - Markdown Chat Importer
"""

import sys
import os

# Add the module to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module
from df_04 import generate_test_data

def main():
    """Run basic markdown import example"""
    print("🚀 DF-04 Markdown Chat Importer - Example 1: Basic Import")
    print("=" * 60)
    
    # Initialize module
    module = Module()
    print(f"✅ Module initialized: {module.name} v{module.version}")
    
    # Check health
    health = module.health_check()
    print(f"✅ Health status: {health['status']}")
    
    # Generate test data
    print("\n📋 Generating test data...")
    test_data = generate_test_data()
    
    # Test different formats
    for format_name, markdown_text in test_data.items():
        print(f"\n🔍 Testing {format_name} format...")
        
        # Detect format
        result = module.process({
            "operation": "detect_format",
            "params": {"markdown_data": markdown_text}
        })
        
        if result['status'] == 'success':
            print(f"✅ Format detected: {result['format_detected']}")
            
            # Import data
            import_result = module.process({
                "operation": "import_markdown_data",
                "params": {"markdown_data": markdown_text}
            })
            
            if import_result['status'] == 'success':
                data = import_result['result']
                print(f"✅ Imported {data['sessions_imported']} sessions")
                print(f"✅ Imported {data['messages_imported']} messages")
        
    module.close()
    print("\n✅ Example completed successfully!")

if __name__ == "__main__":
    main()