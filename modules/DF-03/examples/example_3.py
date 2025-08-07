#!/usr/bin/env python3
"""
DF-03 Example 3: Integration with Phoenix Memory System
Phoenix Memory System - Data Foundation Layer

Demonstrates integration patterns with other Phoenix modules and real-world usage scenarios.
"""

import json
import tempfile
import os
import time
from datetime import datetime
from pathlib import Path

# Add parent directory to path for imports
import sys
sys.path.append(str(Path(__file__).parent.parent))

from df_03 import JSONChatImporter, generate_test_data
from module import Module


def main():
    """Demonstrate integration scenarios"""
    print("🚀 DF-03 Example 3: Integration with Phoenix Memory System")
    print("=" * 60)
    
    with tempfile.TemporaryDirectory() as temp_dir:
        # 1. Data pipeline integration
        print("\n1. Data Pipeline Integration")
        data_pipeline_demo(temp_dir)
        
        # 2. Memory conversion workflow
        print("\n2. Memory Conversion Workflow") 
        memory_conversion_demo(temp_dir)
        
        # 3. Real-time import monitoring
        print("\n3. Real-time Import Monitoring")
        monitoring_demo(temp_dir)
        
        # 4. Multi-format processing
        print("\n4. Multi-format Processing")
        multi_format_demo(temp_dir)
        
        # 5. Integration testing
        print("\n5. Integration Testing")
        integration_testing_demo(temp_dir)
        
        print("\n🎉 Integration demonstration completed!")


def data_pipeline_demo(temp_dir: str):
    """Demonstrate data pipeline integration"""
    print("   Setting up data processing pipeline...")
    
    # Simulate a data pipeline: JSON Import -> Processing -> Export
    db_path = os.path.join(temp_dir, "pipeline.db")
    importer = JSONChatImporter(db_path=db_path)
    module = Module()
    
    # Stage 1: Data ingestion
    print("   Stage 1: Data Ingestion")
    chat_sources = create_multiple_chat_sources(temp_dir)
    
    import_sessions = []
    for source_name, file_path in chat_sources.items():
        print(f"     Processing {source_name}...")
        result = module.process({
            "operation": "import_json_file",
            "params": {"file_path": file_path}
        })
        
        if result["status"] == "success":
            import_sessions.append({
                "source": source_name,
                "session_id": result["result"]["session_id"],
                "message_count": result["result"]["success_count"]
            })
    
    print(f"   ✅ Ingested {len(import_sessions)} sources")
    
    # Stage 2: Data processing and analysis
    print("   Stage 2: Data Processing")
    total_messages = 0
    user_activity = {}
    time_distribution = {}
    
    for session in import_sessions:
        session_id = session["session_id"]
        messages = importer.get_session_messages(session_id)
        total_messages += len(messages)
        
        # Analyze user activity
        for msg in messages:
            sender = msg.get('sender', 'unknown')
            user_activity[sender] = user_activity.get(sender, 0) + 1
            
            # Analyze time distribution
            timestamp = msg.get('timestamp', '')
            if timestamp:
                try:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    hour = dt.hour
                    time_distribution[hour] = time_distribution.get(hour, 0) + 1
                except:
                    pass
    
    print(f"   ✅ Processed {total_messages} messages")
    print(f"      Active users: {len(user_activity)}")
    print(f"      Peak activity hour: {max(time_distribution, key=time_distribution.get) if time_distribution else 'N/A'}")
    
    # Stage 3: Report generation
    print("   Stage 3: Report Generation")
    report = generate_pipeline_report(import_sessions, user_activity, time_distribution)
    
    report_file = os.path.join(temp_dir, "pipeline_report.json")
    with open(report_file, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"   ✅ Generated report: {report_file}")
    
    importer.close()
    module.close()


def memory_conversion_demo(temp_dir: str):
    """Demonstrate conversion to Phoenix Memory format"""
    print("   Converting chat data to Phoenix Memory format...")
    
    importer = JSONChatImporter(db_path=os.path.join(temp_dir, "memory.db"))
    
    # Import sample data
    test_data = {
        "messages": [
            {
                "id": "mem_001",
                "sender": "analyst",
                "content": "We should implement machine learning for pattern detection",
                "timestamp": "2024-01-01T10:00:00Z"
            },
            {
                "id": "mem_002",
                "sender": "developer", 
                "content": "I agree. Python's scikit-learn would be perfect for this",
                "timestamp": "2024-01-01T10:01:00Z"
            },
            {
                "id": "mem_003",
                "sender": "manager",
                "content": "Let's schedule a meeting to discuss the technical requirements",
                "timestamp": "2024-01-01T10:02:00Z"
            }
        ]
    }
    
    test_file = os.path.join(temp_dir, "memory_test.json")
    with open(test_file, 'w') as f:
        json.dump(test_data, f)
    
    result = importer.import_json_file(test_file)
    session_id = result['session_id']
    
    # Convert to Phoenix Memory format
    messages = importer.get_session_messages(session_id)
    phoenix_memories = []
    
    for msg in messages:
        memory_item = {
            "id": f"memory_{msg['message_id']}",
            "content": msg['content'],
            "author": msg['sender'],
            "timestamp": msg['timestamp'],
            "source": "chat_import",
            "type": "conversation",
            "metadata": {
                "original_session": session_id,
                "import_date": msg['import_date'],
                "message_type": "text"
            },
            "tags": extract_tags_from_content(msg['content']),
            "priority": calculate_priority(msg['content'])
        }
        phoenix_memories.append(memory_item)
    
    print(f"   ✅ Converted {len(phoenix_memories)} messages to Phoenix Memory format")
    
    # Save converted memories
    memory_file = os.path.join(temp_dir, "phoenix_memories.json")
    with open(memory_file, 'w') as f:
        json.dump(phoenix_memories, f, indent=2)
    
    print(f"   ✅ Saved Phoenix memories: {memory_file}")
    
    # Display sample conversion
    sample_memory = phoenix_memories[0]
    print(f"   Sample conversion:")
    print(f"     Content: {sample_memory['content'][:50]}...")
    print(f"     Tags: {sample_memory['tags']}")
    print(f"     Priority: {sample_memory['priority']}")
    
    importer.close()


def monitoring_demo(temp_dir: str):
    """Demonstrate real-time import monitoring"""
    print("   Setting up import monitoring...")
    
    importer = JSONChatImporter(db_path=os.path.join(temp_dir, "monitoring.db"))
    
    # Simulate monitored imports
    monitoring_data = []
    
    for i in range(3):
        print(f"     Import batch {i+1}/3...")
        
        # Create batch data
        batch_data = {
            "messages": [
                {
                    "id": f"batch_{i}_msg_{j}",
                    "sender": f"user_{j % 5}",
                    "content": f"Batch {i+1} message {j+1}",
                    "timestamp": f"2024-01-0{i+1}T10:{j:02d}:00Z"
                }
                for j in range(20)  # 20 messages per batch
            ]
        }
        
        batch_file = os.path.join(temp_dir, f"batch_{i+1}.json")
        with open(batch_file, 'w') as f:
            json.dump(batch_data, f)
        
        # Monitor import performance
        start_time = time.time()
        result = importer.import_json_file(batch_file)
        end_time = time.time()
        
        import_duration = end_time - start_time
        
        monitoring_data.append({
            "batch": i + 1,
            "session_id": result['session_id'],
            "messages": result['success_count'],
            "errors": result['error_count'],
            "duration": import_duration,
            "rate": result['success_count'] / import_duration if import_duration > 0 else 0
        })
        
        print(f"       Messages: {result['success_count']}, Duration: {import_duration:.2f}s")
    
    # Generate monitoring report
    total_messages = sum(batch['messages'] for batch in monitoring_data)
    total_duration = sum(batch['duration'] for batch in monitoring_data)
    average_rate = total_messages / total_duration if total_duration > 0 else 0
    
    print(f"   ✅ Monitoring summary:")
    print(f"      Total batches: {len(monitoring_data)}")
    print(f"      Total messages: {total_messages}")
    print(f"      Total duration: {total_duration:.2f}s")
    print(f"      Average rate: {average_rate:.1f} messages/second")
    
    importer.close()


def multi_format_demo(temp_dir: str):
    """Demonstrate processing multiple chat formats"""
    print("   Processing multiple chat formats...")
    
    importer = JSONChatImporter(db_path=os.path.join(temp_dir, "multi_format.db"))
    
    # Create different format files
    formats = {
        "slack_export": {
            "messages": [
                {
                    "id": "slack_001",
                    "sender": "slack_user",
                    "content": "Message from Slack export",
                    "timestamp": "2024-01-01T10:00:00Z"
                }
            ]
        },
        "discord_backup": {
            "messages": [
                {
                    "id": "123456789",
                    "author": "discord_user",
                    "content": "Message from Discord backup",
                    "timestamp": "2024-01-01T10:01:00Z"
                }
            ]
        },
        "telegram_history": {
            "conversations": [
                {
                    "id": "telegram_conv",
                    "messages": [
                        {
                            "message_id": "telegram_001",
                            "text": "Message from Telegram history",
                            "date": "2024-01-01T10:02:00Z",
                            "author": "telegram_user"
                        }
                    ]
                }
            ]
        }
    }
    
    format_results = {}
    
    for format_name, data in formats.items():
        print(f"     Processing {format_name}...")
        
        format_file = os.path.join(temp_dir, f"{format_name}.json")
        with open(format_file, 'w') as f:
            json.dump(data, f)
        
        try:
            result = importer.import_json_file(format_file)
            format_results[format_name] = {
                "status": "success",
                "messages": result['success_count'],
                "session_id": result['session_id']
            }
            print(f"       ✅ Success: {result['success_count']} messages")
        except Exception as e:
            format_results[format_name] = {
                "status": "error",
                "error": str(e)
            }
            print(f"       ❌ Error: {e}")
    
    # Summary
    successful_formats = [name for name, result in format_results.items() 
                         if result['status'] == 'success']
    total_imported = sum(result.get('messages', 0) for result in format_results.values())
    
    print(f"   ✅ Multi-format processing complete:")
    print(f"      Successful formats: {len(successful_formats)}/{len(formats)}")
    print(f"      Total messages imported: {total_imported}")
    
    importer.close()


def integration_testing_demo(temp_dir: str):
    """Demonstrate integration testing scenarios"""
    print("   Running integration tests...")
    
    module = Module()
    
    # Test 1: Module lifecycle
    print("     Test 1: Module lifecycle...")
    health = module.health_check()
    assert health['status'] == 'healthy', "Module should be healthy"
    print("       ✅ Module lifecycle test passed")
    
    # Test 2: End-to-end workflow
    print("     Test 2: End-to-end workflow...")
    test_data = generate_test_data()
    test_file = os.path.join(temp_dir, "integration_test.json")
    
    with open(test_file, 'w') as f:
        json.dump(test_data, f)
    
    # Import
    import_result = module.process({
        "operation": "import_json_file",
        "params": {"file_path": test_file}
    })
    assert import_result['status'] == 'success', "Import should succeed"
    
    session_id = import_result['result']['session_id']
    
    # Verify session
    session_result = module.process({
        "operation": "get_session",
        "params": {"session_id": session_id}
    })
    assert session_result['status'] == 'success', "Session retrieval should succeed"
    
    # Get statistics
    stats_result = module.process({
        "operation": "get_statistics"
    })
    assert stats_result['status'] == 'success', "Statistics should be available"
    
    print("       ✅ End-to-end workflow test passed")
    
    # Test 3: Error handling
    print("     Test 3: Error handling...")
    error_result = module.process({
        "operation": "import_json_file",
        "params": {"file_path": "nonexistent.json"}
    })
    assert error_result['status'] == 'error', "Should handle missing file error"
    print("       ✅ Error handling test passed")
    
    print("   ✅ All integration tests passed")
    
    module.close()


def create_multiple_chat_sources(temp_dir: str) -> dict:
    """Create multiple chat source files"""
    sources = {
        "team_standup": {
            "messages": [
                {"id": "standup_1", "sender": "manager", "content": "Daily standup meeting", "timestamp": "2024-01-01T09:00:00Z"},
                {"id": "standup_2", "sender": "dev1", "content": "Working on feature X", "timestamp": "2024-01-01T09:01:00Z"},
                {"id": "standup_3", "sender": "dev2", "content": "Fixing bug Y", "timestamp": "2024-01-01T09:02:00Z"}
            ]
        },
        "project_discussion": {
            "messages": [
                {"id": "proj_1", "sender": "architect", "content": "System design review", "timestamp": "2024-01-01T14:00:00Z"},
                {"id": "proj_2", "sender": "dev1", "content": "Database schema looks good", "timestamp": "2024-01-01T14:01:00Z"}
            ]
        },
        "support_channel": {
            "messages": [
                {"id": "support_1", "sender": "user", "content": "Need help with login", "timestamp": "2024-01-01T16:00:00Z"},
                {"id": "support_2", "sender": "support", "content": "Try clearing cache", "timestamp": "2024-01-01T16:01:00Z"}
            ]
        }
    }
    
    file_paths = {}
    for source_name, data in sources.items():
        file_path = os.path.join(temp_dir, f"{source_name}.json")
        with open(file_path, 'w') as f:
            json.dump(data, f)
        file_paths[source_name] = file_path
    
    return file_paths


def generate_pipeline_report(sessions, user_activity, time_distribution):
    """Generate a pipeline processing report"""
    return {
        "report_type": "data_pipeline",
        "timestamp": datetime.now().isoformat(),
        "summary": {
            "total_sessions": len(sessions),
            "total_messages": sum(s["message_count"] for s in sessions),
            "active_users": len(user_activity),
            "time_span": len(time_distribution)
        },
        "sessions": sessions,
        "user_activity": dict(sorted(user_activity.items(), key=lambda x: x[1], reverse=True)[:10]),
        "time_distribution": time_distribution
    }


def extract_tags_from_content(content: str) -> list:
    """Extract tags from message content"""
    tags = []
    content_lower = content.lower()
    
    # Technical tags
    if any(word in content_lower for word in ['python', 'javascript', 'code', 'programming']):
        tags.append('technical')
    
    # Meeting tags
    if any(word in content_lower for word in ['meeting', 'standup', 'discussion']):
        tags.append('meeting')
    
    # Support tags
    if any(word in content_lower for word in ['help', 'issue', 'problem', 'bug']):
        tags.append('support')
    
    # Project tags
    if any(word in content_lower for word in ['project', 'feature', 'requirement']):
        tags.append('project')
    
    return tags


def calculate_priority(content: str) -> str:
    """Calculate priority based on content"""
    content_lower = content.lower()
    
    if any(word in content_lower for word in ['urgent', 'critical', 'emergency']):
        return 'high'
    elif any(word in content_lower for word in ['important', 'priority', 'asap']):
        return 'medium'
    else:
        return 'low'


if __name__ == "__main__":
    main()