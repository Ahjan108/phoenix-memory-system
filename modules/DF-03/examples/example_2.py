#!/usr/bin/env python3
"""
DF-03 Example 2: Advanced JSON Chat Import Features
Phoenix Memory System - Data Foundation Layer

Demonstrates advanced features like batch processing, error handling, and performance testing.
"""

import json
import tempfile
import os
import time
from pathlib import Path

# Add parent directory to path for imports
import sys
sys.path.append(str(Path(__file__).parent.parent))

from df_03 import JSONChatImporter, generate_test_data
from module import Module


def main():
    """Demonstrate advanced JSON chat import features"""
    print("🚀 DF-03 Example 2: Advanced JSON Chat Import Features")
    print("=" * 60)
    
    with tempfile.TemporaryDirectory() as temp_dir:
        db_path = os.path.join(temp_dir, "advanced_demo.db")
        importer = JSONChatImporter(db_path=db_path)
        
        # 1. Batch import demonstration
        print("\n1. Batch Import Demonstration")
        batch_import_demo(importer, temp_dir)
        
        # 2. Error handling demonstration
        print("\n2. Error Handling Demonstration")
        error_handling_demo(importer, temp_dir)
        
        # 3. Performance testing
        print("\n3. Performance Testing")
        performance_testing_demo(importer, temp_dir)
        
        # 4. Advanced search and filtering
        print("\n4. Advanced Search and Filtering")
        search_demo(importer, temp_dir)
        
        # 5. Session management
        print("\n5. Session Management")
        session_management_demo(importer)
        
        importer.close()
        print("\n🎉 Advanced features demonstration completed!")


def batch_import_demo(importer: JSONChatImporter, temp_dir: str):
    """Demonstrate batch import of multiple files"""
    print("   Creating multiple chat files...")
    
    # Create multiple chat files
    chat_files = []
    for i in range(5):
        chat_data = {
            "messages": [
                {
                    "id": f"msg_{j}_{i}",
                    "sender": f"user_{j % 3}",
                    "content": f"Message {j} from file {i+1}",
                    "timestamp": f"2024-01-0{i+1}T10:{j:02d}:00Z"
                }
                for j in range(10)  # 10 messages per file
            ]
        }
        
        file_path = os.path.join(temp_dir, f"chat_batch_{i+1}.json")
        with open(file_path, 'w') as f:
            json.dump(chat_data, f)
        chat_files.append(file_path)
    
    print(f"   ✅ Created {len(chat_files)} chat files")
    
    # Import all files
    print("   Importing files...")
    import_results = []
    start_time = time.time()
    
    for file_path in chat_files:
        result = importer.import_json_file(file_path)
        import_results.append(result)
    
    end_time = time.time()
    
    # Report results
    total_messages = sum(r['success_count'] for r in import_results)
    total_time = end_time - start_time
    
    print(f"   ✅ Batch import completed:")
    print(f"      Files processed: {len(import_results)}")
    print(f"      Total messages: {total_messages}")
    print(f"      Total time: {total_time:.2f} seconds")
    print(f"      Rate: {total_messages/total_time:.1f} messages/second")


def error_handling_demo(importer: JSONChatImporter, temp_dir: str):
    """Demonstrate error handling capabilities"""
    print("   Testing error handling scenarios...")
    
    # Test 1: Invalid JSON
    print("   1. Testing invalid JSON handling...")
    invalid_file = os.path.join(temp_dir, "invalid.json")
    with open(invalid_file, 'w') as f:
        f.write('{ "messages": [ invalid json } ')
    
    try:
        importer.import_json_file(invalid_file)
        print("   ❌ Should have failed with invalid JSON")
    except json.JSONDecodeError:
        print("   ✅ Correctly handled invalid JSON")
    
    # Test 2: Missing file
    print("   2. Testing missing file handling...")
    try:
        importer.import_json_file("nonexistent_file.json")
        print("   ❌ Should have failed with missing file")
    except FileNotFoundError:
        print("   ✅ Correctly handled missing file")
    
    # Test 3: Malformed messages
    print("   3. Testing malformed message handling...")
    malformed_data = {
        "messages": [
            {
                "id": "good_msg",
                "sender": "user1",
                "content": "This is a good message",
                "timestamp": "2024-01-01T10:00:00Z"
            },
            {
                # Missing required fields
                "id": "bad_msg_1"
            },
            {
                "id": "bad_msg_2",
                "sender": "",  # Empty sender
                "content": "",  # Empty content
                "timestamp": "invalid_timestamp"
            },
            {
                "id": "good_msg_2",
                "sender": "user2", 
                "content": "Another good message",
                "timestamp": "2024-01-01T10:01:00Z"
            }
        ]
    }
    
    malformed_file = os.path.join(temp_dir, "malformed.json")
    with open(malformed_file, 'w') as f:
        json.dump(malformed_data, f)
    
    result = importer.import_json_file(malformed_file)
    print(f"   ✅ Handled malformed messages:")
    print(f"      Success: {result['success_count']}")
    print(f"      Errors: {result['error_count']}")


def performance_testing_demo(importer: JSONChatImporter, temp_dir: str):
    """Demonstrate performance with larger datasets"""
    print("   Creating large dataset for performance testing...")
    
    # Create a large dataset
    large_data = {
        "messages": [
            {
                "id": f"perf_msg_{i}",
                "sender": f"user_{i % 100}",  # 100 different users
                "content": f"Performance test message {i} with some content to make it realistic",
                "timestamp": f"2024-01-01T{(i//3600):02d}:{(i//60)%60:02d}:{i%60:02d}Z"
            }
            for i in range(5000)  # 5000 messages
        ]
    }
    
    large_file = os.path.join(temp_dir, "large_dataset.json")
    with open(large_file, 'w') as f:
        json.dump(large_data, f)
    
    file_size = os.path.getsize(large_file) / (1024 * 1024)  # Size in MB
    print(f"   ✅ Created dataset with {len(large_data['messages'])} messages ({file_size:.1f} MB)")
    
    # Import and measure performance
    print("   Importing large dataset...")
    start_time = time.time()
    result = importer.import_json_file(large_file)
    end_time = time.time()
    
    import_time = end_time - start_time
    messages_per_second = result['success_count'] / import_time
    mb_per_second = file_size / import_time
    
    print(f"   ✅ Performance results:")
    print(f"      Messages imported: {result['success_count']}")
    print(f"      Import time: {import_time:.2f} seconds")
    print(f"      Rate: {messages_per_second:.1f} messages/second")
    print(f"      Throughput: {mb_per_second:.1f} MB/second")


def search_demo(importer: JSONChatImporter, temp_dir: str):
    """Demonstrate search and filtering capabilities"""
    print("   Creating searchable dataset...")
    
    # Create dataset with searchable content
    search_data = {
        "messages": [
            {
                "id": "search_1",
                "sender": "alice",
                "content": "I love programming in Python",
                "timestamp": "2024-01-01T10:00:00Z"
            },
            {
                "id": "search_2", 
                "sender": "bob",
                "content": "JavaScript is also great for web development",
                "timestamp": "2024-01-01T10:01:00Z"
            },
            {
                "id": "search_3",
                "sender": "alice",
                "content": "Python has amazing libraries for data science",
                "timestamp": "2024-01-01T10:02:00Z"
            },
            {
                "id": "search_4",
                "sender": "charlie",
                "content": "Let's discuss the project requirements",
                "timestamp": "2024-01-01T10:03:00Z"
            }
        ]
    }
    
    search_file = os.path.join(temp_dir, "searchable.json")
    with open(search_file, 'w') as f:
        json.dump(search_data, f)
    
    result = importer.import_json_file(search_file)
    session_id = result['session_id']
    
    print(f"   ✅ Created searchable dataset with {result['success_count']} messages")
    
    # Test different searches
    search_terms = ["Python", "alice", "project", "nonexistent"]
    
    for term in search_terms:
        messages = importer.get_session_messages(session_id)
        matching_messages = [
            msg for msg in messages 
            if term.lower() in msg['content'].lower() or term.lower() in msg['sender'].lower()
        ]
        
        print(f"   Search '{term}': {len(matching_messages)} results")
        for msg in matching_messages[:2]:  # Show first 2 results
            print(f"      - {msg['sender']}: {msg['content'][:40]}...")


def session_management_demo(importer: JSONChatImporter):
    """Demonstrate session management capabilities"""
    print("   Testing session management...")
    
    # Get all sessions
    stats = importer.get_import_statistics()
    print(f"   ✅ Total sessions in database: {stats['total_sessions']}")
    print(f"   ✅ Total messages in database: {stats['total_messages']}")
    
    # Test getting non-existent session
    fake_session = importer.get_import_session("fake-session-id")
    if fake_session is None:
        print("   ✅ Correctly handled non-existent session request")
    else:
        print("   ❌ Should have returned None for non-existent session")


if __name__ == "__main__":
    main()