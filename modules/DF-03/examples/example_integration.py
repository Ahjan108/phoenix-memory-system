#!/usr/bin/env python3
"""
DF-03: JSON Chat Importer - Integration Example
Phoenix Memory System - Integration with other modules and external systems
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


def main():
    """Integration example with multiple chat platforms"""
    print("🚀 DF-03: JSON Chat Importer - Integration Example")
    print("=" * 70)
    
    # Initialize the module
    print("1. Initializing JSON Chat Importer...")
    importer = Module()
    
    # Test health and connectivity
    health = importer.health_check()
    print(f"   Module Health: {health['status']}")
    
    try:
        # Create test data for different platforms
        discord_data = [
            {
                "id": "discord_001",
                "timestamp": "2024-01-15T14:30:00Z",
                "sender": "phoenix_dev",
                "content": "Hey everyone! New Phoenix Memory System update is live! 🚀",
                "type": "text",
                "metadata": {"platform": "discord", "guild": "Phoenix Development"}
            },
            {
                "id": "discord_002",
                "timestamp": "2024-01-15T14:32:15Z",
                "sender": "data_engineer",
                "content": "Amazing work! The JSON importer is exactly what we needed.",
                "type": "text",
                "metadata": {"platform": "discord", "reactions": 5}
            }
        ]
        
        slack_data = [
            {
                "id": "slack_001",
                "timestamp": "2024-01-15T15:00:00",
                "sender": "alice_pm",
                "content": "Phoenix Memory System integration meeting in 10 minutes! 📅",
                "type": "text",
                "metadata": {"platform": "slack", "channel": "general"}
            },
            {
                "id": "slack_002",
                "timestamp": "2024-01-15T15:02:00",
                "sender": "bob_dev",
                "content": "I'll demo the JSON chat importer module. It handles multiple formats!",
                "type": "text",
                "metadata": {"platform": "slack", "thread": True}
            }
        ]
        
        # Import Discord data
        print("\n2. Importing Discord chat data...")
        with tempfile.NamedTemporaryFile(mode='w', suffix='_discord.json', delete=False) as f:
            json.dump(discord_data, f)
            discord_file = f.name
        
        discord_result = importer.process({
            "operation": "import_json_file",
            "params": {"file_path": discord_file}
        })
        
        if discord_result["status"] == "success":
            print(f"   ✅ Discord: {discord_result['result']['messages_imported']} messages")
            discord_session_id = discord_result['result']['session_id']
        
        # Import Slack data
        print("\n3. Importing Slack chat data...")
        with tempfile.NamedTemporaryFile(mode='w', suffix='_slack.json', delete=False) as f:
            json.dump(slack_data, f)
            slack_file = f.name
        
        slack_result = importer.process({
            "operation": "import_json_file",
            "params": {"file_path": slack_file}
        })
        
        if slack_result["status"] == "success":
            print(f"   ✅ Slack: {slack_result['result']['messages_imported']} messages")
            slack_session_id = slack_result['result']['session_id']
        
        # Cross-platform search
        print("\n4. Cross-platform analysis...")
        search_result = importer.process({
            "operation": "search_messages",
            "params": {"query": "Phoenix"}
        })
        
        if search_result["status"] == "success":
            messages = search_result["result"]
            platforms = set()
            for msg in messages:
                metadata = json.loads(msg['metadata']) if isinstance(msg['metadata'], str) else msg['metadata']
                platforms.add(metadata.get('platform', 'unknown'))
            
            print(f"   Found {len(messages)} messages mentioning 'Phoenix' across {len(platforms)} platforms")
            print(f"   Platforms: {', '.join(platforms)}")
        
        # Generate statistics
        print("\n5. Integration statistics...")
        stats_result = importer.process({
            "operation": "get_statistics"
        })
        
        if stats_result["status"] == "success":
            stats = stats_result["result"]
            print(f"   Total sessions: {stats['session_count']}")
            print(f"   Total messages: {stats['message_count']}")
            print(f"   Unique participants: {stats['participant_count']}")
        
        # Export to memory format
        print("\n6. Memory system integration...")
        memory_items = []
        
        all_sessions = importer.process({"operation": "list_sessions"})
        if all_sessions["status"] == "success":
            for session in all_sessions["result"]:
                memory_item = {
                    "content": f"Chat session: {session['title']} ({session['message_count']} messages)",
                    "type": "conversation_summary",
                    "source": "json_importer",
                    "metadata": {
                        "session_id": session['session_id'],
                        "participants": session['participants'],
                        "message_count": session['message_count']
                    },
                    "tags": "chat_import,conversation",
                    "confidence": 1.0
                }
                memory_items.append(memory_item)
        
        print(f"   Created {len(memory_items)} memory items for integration")
        
        print("\n✅ Integration example completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Error during integration: {e}")
        
    finally:
        # Clean up
        for temp_file in [discord_file, slack_file]:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
        importer.close()


if __name__ == "__main__":
    main()