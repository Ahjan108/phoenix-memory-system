#!/usr/bin/env python3
"""
DF-04 Example 3: File Import and Validation
Phoenix Memory System - Markdown Chat Importer
"""

import sys
import os
import tempfile

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module
from df_04 import generate_test_data

def main():
    """Run file import example"""
    print("🚀 DF-04 Markdown Chat Importer - Example 3: File Import")
    print("=" * 60)
    
    module = Module()
    test_data = generate_test_data()
    
    # Create temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
        f.write(test_data['discord_md'])
        temp_file = f.name
    
    try:
        print(f"📁 Created test file: {temp_file}")
        
        # Import file
        result = module.process({
            "operation": "import_markdown_file",
            "params": {"file_path": temp_file}
        })
        
        if result['status'] == 'success':
            data = result['result']
            print(f"✅ File imported successfully")
            print(f"✅ Sessions: {data['sessions_imported']}")
            print(f"✅ Messages: {data['messages_imported']}")
            print(f"✅ Format: {data['format_detected']}")
        else:
            print(f"❌ Import failed: {result.get('error', 'Unknown error')}")
        
        # Get stats
        stats_result = module.process({"operation": "get_stats"})
        if stats_result['status'] == 'success':
            stats = stats_result['result']
            print(f"📊 Total imports: {stats['total_imports']}")
            print(f"📊 Successful: {stats['successful_imports']}")
    
    finally:
        os.unlink(temp_file)
        print("🗑️  Cleaned up temporary file")
    
    module.close()
    print("\n✅ Example completed successfully!")

if __name__ == "__main__":
    main()