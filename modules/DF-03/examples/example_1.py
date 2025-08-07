#!/usr/bin/env python3
"""
DF-03 Example 1: Basic JSON Chat Import Operations
Phoenix Memory System - Data Foundation Layer

Demonstrates basic usage of the JSON Chat Importer module.
"""

import json
import tempfile
import os
from pathlib import Path

# Add parent directory to path for imports
import sys
sys.path.append(str(Path(__file__).parent.parent))

from df_03 import JSONChatImporter, generate_test_data
from module import Module


def main():
    """Demonstrate basic JSON chat import operations"""
    print("🚀 DF-03 Example 1: Basic JSON Chat Import Operations")
    print("=" * 60)
    
    # Create temporary directory for demo
    with tempfile.TemporaryDirectory() as temp_dir:
        db_path = os.path.join(temp_dir, "demo.db")
        
        # 1. Initialize the importer
        print("\n1. Initializing JSON Chat Importer...")
        importer = JSONChatImporter(db_path=db_path)
        print("✅ Importer initialized successfully")
        
        # 2. Create sample JSON data
        print("\n2. Creating sample JSON data...")
        test_data = generate_test_data()
        print(f"✅ Generated test data with {len(test_data['messages'])} messages")
        
        # Save test data to file
        test_file = os.path.join(temp_dir, "sample_chat.json")
        with open(test_file, 'w') as f:
            json.dump(test_data, f, indent=2)
        print(f"✅ Saved test data to {test_file}")
        
        # 3. Import the JSON file
        print("\n3. Importing JSON file...")
        import_result = importer.import_json_file(test_file)
        print(f"✅ Import completed:")
        print(f"   Session ID: {import_result['session_id']}")
        print(f"   Total messages: {import_result['total_messages']}")
        print(f"   Success count: {import_result['success_count']}")
        print(f"   Error count: {import_result['error_count']}")
        
        session_id = import_result['session_id']
        
        # 4. Get session details
        print("\n4. Getting session details...")
        session = importer.get_import_session(session_id)
        if session:
            print(f"✅ Session details:")
            print(f"   Source file: {session['source_file']}")
            print(f"   Import date: {session['import_date']}")
            print(f"   Status: {session['status']}")
        
        # 5. Get messages from session
        print("\n5. Getting messages from session...")
        messages = importer.get_session_messages(session_id)
        print(f"✅ Retrieved {len(messages)} messages:")
        for i, msg in enumerate(messages[:2]):  # Show first 2 messages
            print(f"   Message {i+1}:")
            print(f"     Sender: {msg['sender']}")
            print(f"     Content: {msg['content'][:50]}...")
            print(f"     Timestamp: {msg['timestamp']}")
        
        # 6. Get import statistics
        print("\n6. Getting import statistics...")
        stats = importer.get_import_statistics()
        print(f"✅ Import statistics:")
        print(f"   Total sessions: {stats['total_sessions']}")
        print(f"   Total messages: {stats['total_messages']}")
        
        # 7. Test with Module interface
        print("\n7. Testing Module interface...")
        module = Module()
        
        # Health check
        health = module.health_check()
        print(f"✅ Module health: {health['status']}")
        
        # Import using module interface
        module_result = module.process({
            "operation": "import_json_file",
            "params": {"file_path": test_file}
        })
        
        if module_result["status"] == "success":
            print(f"✅ Module import successful")
            print(f"   Session ID: {module_result['result']['session_id']}")
        
        # Get statistics using module interface
        stats_result = module.process({
            "operation": "get_statistics"
        })
        
        if stats_result["status"] == "success":
            print(f"✅ Module statistics retrieved")
            stats = stats_result["result"]
            print(f"   Total sessions: {stats['total_sessions']}")
            print(f"   Total messages: {stats['total_messages']}")
        
        # Clean up
        importer.close()
        module.close()
        
        print("\n🎉 Basic JSON Chat Import demonstration completed!")
        print("=" * 60)


def demo_different_formats():
    """Demonstrate importing different JSON formats"""
    print("\n📁 Demonstrating different JSON formats...")
    
    formats = {
        "slack": {
            "messages": [
                {
                    "id": "msg_001",
                    "sender": "alice",
                    "content": "Hello from Slack!",
                    "timestamp": "2024-01-01T10:00:00Z"
                }
            ]
        },
        "discord": {
            "messages": [
                {
                    "id": "123456789",
                    "author": "bob",
                    "content": "Hello from Discord!",
                    "timestamp": "2024-01-01T10:01:00Z"
                }
            ]
        },
        "conversations": {
            "conversations": [
                {
                    "id": "conv_001",
                    "messages": [
                        {
                            "message_id": "msg_001",
                            "text": "Hello from generic format!",
                            "date": "2024-01-01T10:02:00Z",
                            "author": "charlie"
                        }
                    ]
                }
            ]
        }
    }
    
    with tempfile.TemporaryDirectory() as temp_dir:
        importer = JSONChatImporter(db_path=os.path.join(temp_dir, "formats.db"))
        
        for format_name, data in formats.items():
            print(f"\n  Testing {format_name} format...")
            
            # Save format data
            format_file = os.path.join(temp_dir, f"{format_name}.json")
            with open(format_file, 'w') as f:
                json.dump(data, f)
            
            # Import the format
            try:
                result = importer.import_json_file(format_file)
                print(f"  ✅ {format_name}: {result['success_count']} messages imported")
            except Exception as e:
                print(f"  ❌ {format_name}: Import failed - {e}")
        
        importer.close()


if __name__ == "__main__":
    main()
    demo_different_formats()