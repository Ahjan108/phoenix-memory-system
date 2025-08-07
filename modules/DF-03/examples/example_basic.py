#!/usr/bin/env python3
"""
DF-03: JSON Chat Importer - Basic Example
Phoenix Memory System - Simple JSON import demonstration
"""

import json
import tempfile
import os
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from module import Module
from df_03 import generate_test_data


def main():
    """Basic JSON chat import example"""
    print("🚀 DF-03: JSON Chat Importer - Basic Example")
    print("=" * 50)
    
    # Initialize the module
    print("1. Initializing JSON Chat Importer...")
    importer = Module()
    
    # Check health
    health = importer.health_check()
    print(f"   Health Status: {health['status']}")
    
    # Generate test data
    print("\n2. Creating test JSON file...")
    test_data = generate_test_data()
    
    # Create temporary JSON file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(test_data, f, indent=2)
        temp_file = f.name
    
    print(f"   Created test file: {temp_file}")
    print(f"   Test data contains {len(test_data)} messages")
    
    try:
        # Import the JSON file
        print("\n3. Importing JSON chat data...")
        result = importer.process({
            "operation": "import_json_file",
            "params": {"file_path": temp_file}
        })
        
        if result["status"] == "success":
            print("   ✅ Import successful!")
            print(f"   Session ID: {result['result']['session_id']}")
            print(f"   Messages imported: {result['result']['messages_imported']}")
            print(f"   Participants: {result['result']['participants']}")
        else:
            print(f"   ❌ Import failed: {result.get('message', 'Unknown error')}")
            return
        
        # List all sessions
        print("\n4. Listing all sessions...")
        sessions_result = importer.process({
            "operation": "list_sessions"
        })
        
        if sessions_result["status"] == "success":
            sessions = sessions_result["result"]
            print(f"   Found {len(sessions)} session(s)")
            for session in sessions:
                print(f"   - {session['session_id']}: {session['title']} ({session['message_count']} messages)")
        
        # Search for messages
        print("\n5. Searching for messages...")
        search_result = importer.process({
            "operation": "search_messages",
            "params": {"query": "Hello"}
        })
        
        if search_result["status"] == "success":
            messages = search_result["result"]
            print(f"   Found {len(messages)} message(s) containing 'Hello'")
            for msg in messages:
                print(f"   - {msg['sender']}: {msg['content'][:50]}...")
        
        # Get statistics
        print("\n6. Getting import statistics...")
        stats_result = importer.process({
            "operation": "get_statistics"
        })
        
        if stats_result["status"] == "success":
            stats = stats_result["result"]
            print(f"   Total sessions: {stats['session_count']}")
            print(f"   Total messages: {stats['message_count']}")
            print(f"   Total participants: {stats['participant_count']}")
            if stats['date_range']['start']:
                print(f"   Date range: {stats['date_range']['start']} to {stats['date_range']['end']}")
        
        print("\n✅ Basic example completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Error during example execution: {e}")
        
    finally:
        # Clean up
        if os.path.exists(temp_file):
            os.unlink(temp_file)
        importer.close()


if __name__ == "__main__":
    main()