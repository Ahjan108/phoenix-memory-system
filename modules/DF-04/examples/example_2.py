#!/usr/bin/env python3
"""
DF-04 Example 2: Code Block and Metadata Extraction
Phoenix Memory System - Markdown Chat Importer
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module
from df_04 import generate_test_data

def main():
    """Run code extraction example"""
    print("🚀 DF-04 Markdown Chat Importer - Example 2: Code & Metadata")
    print("=" * 60)
    
    module = Module()
    test_data = generate_test_data()
    
    for format_name, markdown_text in test_data.items():
        print(f"\n📝 Processing {format_name}...")
        
        # Extract code blocks
        result = module.process({
            "operation": "extract_code_blocks",
            "params": {"markdown_data": markdown_text}
        })
        
        if result['status'] == 'success':
            code_blocks = result['result']
            print(f"✅ Found {len(code_blocks)} code blocks")
            
            for i, block in enumerate(code_blocks[:3]):  # Show first 3
                print(f"   Block {i+1}: {block['language']} ({len(block['code'])} chars)")
        
        # Extract metadata
        result = module.process({
            "operation": "extract_metadata",
            "params": {"markdown_data": markdown_text}
        })
        
        if result['status'] == 'success':
            metadata = result['result']
            print(f"✅ Metadata: {metadata.get('total_lines', 0)} lines, {metadata.get('headers', 0)} headers")
    
    module.close()
    print("\n✅ Example completed successfully!")

if __name__ == "__main__":
    main()