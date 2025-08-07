#!/usr/bin/env python3
"""
DF-03: JSON Chat Importer - Advanced Example
Phoenix Memory System - Advanced features and session management
"""

import json
import tempfile
import os
from pathlib import Path
import sys
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from module import Module
from df_03 import JSONChatImporter, ChatSession, ChatMessage


def create_advanced_test_data():
    """Create more complex test data with sessions"""
    return {
        "session_id": "advanced_session_001",
        "title": "Phoenix Memory System Discussion",
        "start_time": "2024-01-15T09:00:00",
        "end_time": "2024-01-15T11:30:00",
        "participants": ["Alice", "Bob", "Charlie", "Diana"],
        "metadata": {
            "platform": "slack",
            "channel": "#phoenix-dev",
            "thread_id": "12345"
        },
        "messages": [
            {
                "id": "msg_001",
                "timestamp": "2024-01-15T09:05:00",
                "sender": "Alice",
                "content": "Good morning team! Let's discuss the Phoenix Memory System roadmap.",
                "type": "text",
                "metadata": {"priority": "high"}
            },
            {
                "id": "msg_002",
                "timestamp": "2024-01-15T09:06:30",
                "sender": "Bob",
                "content": "Great! I've been working on the AI modules. We need pattern recognition.",
                "type": "text",
                "metadata": {"category": "ai"}
            },
            {
                "id": "msg_003",
                "timestamp": "2024-01-15T09:08:15",
                "sender": "Charlie",
                "content": "I can handle the data foundation layer - JSON and MD importers.",
                "type": "text",
                "metadata": {"category": "data"}
            },
            {
                "id": "msg_004",
                "timestamp": "2024-01-15T09:10:00",
                "sender": "Diana",
                "content": "UI components are my focus. CLI, API server, and integrations.",
                "type": "text",
                "metadata": {"category": "ui"}
            },
            {
                "id": "msg_005",
                "timestamp": "2024-01-15T09:12:30",
                "sender": "Alice",
                "content": "Perfect! Let's coordinate our efforts. Here's the module breakdown:\n- DF: Data Foundation (Charlie)\n- AI: Intelligence (Bob)\n- UI: Interfaces (Diana)\n- EN/IT: Engines & Integration (Everyone)",
                "type": "text",
                "metadata": {"action_items": True}
            },
            {
                "id": "msg_006",
                "timestamp": "2024-01-15T09:15:00",
                "sender": "Bob",
                "content": "Should we use a standard interface pattern across all modules?",
                "type": "text",
                "metadata": {"question": True}
            },
            {
                "id": "msg_007",
                "timestamp": "2024-01-15T09:16:45",
                "sender": "Alice",
                "content": "Absolutely! Every module needs: module.py, core.py, tests, README, requirements, examples.",
                "type": "text",
                "metadata": {"answer": True, "requirements": True}
            }
        ]
    }


def main():
    """Advanced JSON chat import example with session management"""
    print("🚀 DF-03: JSON Chat Importer - Advanced Example")
    print("=" * 60)
    
    # Initialize the module
    print("1. Initializing JSON Chat Importer...")
    importer = Module()
    
    # Create advanced test data
    print("\n2. Creating advanced session data...")
    session_data = create_advanced_test_data()
    
    # Create temporary JSON file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(session_data, f, indent=2)
        temp_file = f.name
    
    print(f"   Created session file: {temp_file}")
    print(f"   Session: {session_data['title']}")
    print(f"   Participants: {len(session_data['participants'])}")
    print(f"   Messages: {len(session_data['messages'])}")
    
    try:
        # Import the session data
        print("\n3. Importing session data...")
        result = importer.process({
            "operation": "import_json_file",
            "params": {"file_path": temp_file}
        })
        
        if result["status"] == "success":
            session_id = result['result']['session_id']
            print("   ✅ Session import successful!")
            print(f"   Session ID: {session_id}")
            print(f"   Messages imported: {result['result']['messages_imported']}")
        else:
            print(f"   ❌ Import failed: {result.get('message', 'Unknown error')}")
            return
        
        # Retrieve the specific session
        print("\n4. Retrieving session details...")
        session_result = importer.process({
            "operation": "get_session",
            "params": {"session_id": session_id}
        })
        
        if session_result["status"] == "success":
            session_info = session_result["result"]
            print(f"   Session: {session_info['title']}")
            print(f"   Messages: {session_info['message_count']}")
            print(f"   Participants: {', '.join(session_info['participants'])}")
        
        # Advanced search with different queries
        print("\n5. Advanced message searching...")
        
        search_queries = [
            ("Phoenix", "Project name"),
            ("modules", "Technical discussion"),
            ("Alice", "Messages from Alice"),
            ("action_items", "Action items (metadata search)")
        ]
        
        for query, description in search_queries:
            search_result = importer.process({
                "operation": "search_messages",
                "params": {
                    "query": query,
                    "session_id": session_id
                }
            })
            
            if search_result["status"] == "success":
                messages = search_result["result"]
                print(f"   {description}: {len(messages)} message(s)")
                
                for msg in messages[:2]:  # Show first 2 results
                    content_preview = msg['content'][:80] + "..." if len(msg['content']) > 80 else msg['content']
                    print(f"     - {msg['sender']}: {content_preview}")
        
        # Session-specific statistics
        print("\n6. Session analysis...")
        
        # Get all messages in the session for analysis
        all_messages_result = importer.process({
            "operation": "search_messages",
            "params": {
                "query": "",  # Empty query returns all messages
                "session_id": session_id
            }
        })
        
        if all_messages_result["status"] == "success":
            messages = all_messages_result["result"]
            
            # Analyze message patterns
            participant_counts = {}
            message_types = {}
            
            for msg in messages:
                sender = msg['sender']
                msg_type = msg['message_type']
                
                participant_counts[sender] = participant_counts.get(sender, 0) + 1
                message_types[msg_type] = message_types.get(msg_type, 0) + 1
            
            print(f"   Message distribution:")
            for participant, count in participant_counts.items():
                percentage = (count / len(messages)) * 100
                print(f"     - {participant}: {count} messages ({percentage:.1f}%)")
            
            print(f"   Message types:")
            for msg_type, count in message_types.items():
                print(f"     - {msg_type}: {count} messages")
        
        # Direct importer usage (lower-level API)
        print("\n7. Direct importer API usage...")
        
        # Create a separate importer instance for direct access
        direct_importer = JSONChatImporter()
        
        # Get session using direct API
        session_obj = direct_importer.get_session(session_id)
        if session_obj:
            print(f"   Direct API session retrieval successful")
            print(f"   Session object type: {type(session_obj).__name__}")
            print(f"   Messages in session: {len(session_obj.messages)}")
            
            # Analyze message timestamps
            if session_obj.messages:
                first_msg = session_obj.messages[0]
                last_msg = session_obj.messages[-1]
                print(f"   Time span: {first_msg.timestamp} to {last_msg.timestamp}")
        
        direct_importer.close()
        
        # Multiple file import simulation
        print("\n8. Batch import simulation...")
        
        # Create multiple test files
        batch_files = []
        for i in range(3):
            batch_data = [
                {
                    "id": f"batch_{i}_msg_001",
                    "timestamp": f"2024-01-{16+i}T10:00:00",
                    "sender": f"User{i+1}",
                    "content": f"This is batch {i+1} message 1",
                    "type": "text"
                },
                {
                    "id": f"batch_{i}_msg_002",
                    "timestamp": f"2024-01-{16+i}T10:05:00",
                    "sender": f"User{i+2}",
                    "content": f"This is batch {i+1} message 2",
                    "type": "text"
                }
            ]
            
            with tempfile.NamedTemporaryFile(mode='w', suffix=f'_batch_{i}.json', delete=False) as f:
                json.dump(batch_data, f)
                batch_files.append(f.name)
        
        # Import all batch files
        batch_results = []
        for i, batch_file in enumerate(batch_files):
            result = importer.process({
                "operation": "import_json_file",
                "params": {"file_path": batch_file}
            })
            batch_results.append(result)
            
            if result["status"] == "success":
                print(f"   Batch {i+1}: {result['result']['messages_imported']} messages imported")
        
        # Final statistics
        print("\n9. Final statistics...")
        final_stats = importer.process({
            "operation": "get_statistics"
        })
        
        if final_stats["status"] == "success":
            stats = final_stats["result"]
            print(f"   Total sessions: {stats['session_count']}")
            print(f"   Total messages: {stats['message_count']}")
            print(f"   Total participants: {stats['participant_count']}")
        
        print("\n✅ Advanced example completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Error during advanced example: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        # Clean up all temporary files
        for file_path in [temp_file] + batch_files:
            if os.path.exists(file_path):
                os.unlink(file_path)
        
        importer.close()


if __name__ == "__main__":
    main()