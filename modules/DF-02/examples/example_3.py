#!/usr/bin/env python3
"""
DF-02 Example 3: Advanced Features and Error Handling
Demonstrates format detection, timestamp parsing, and robust error handling.
"""

import json
import tempfile
import os
from datetime import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from module import Module


def main():
    """Example 3: Advanced features and error handling"""
    print("🚀 DF-02 Example 3: Advanced Features and Error Handling")
    print("=" * 60)
    
    # Initialize the module
    module = Module()
    
    # Test format detection with various chat formats
    print("🔍 Testing Format Detection")
    print("-" * 30)
    
    test_contents = {
        "WhatsApp": "[12/25/2023 10:30:15] John: Hello!",
        "Telegram": "[2023-12-25 10:30:15] Alice: Hello!\n[2023-12-25 10:31:22] Bob: forwarded message",
        "Discord": "[12/25/2023 10:30:15] User#1234: Hello Discord!",
        "Generic": "John: Hello!\nSarah: Hi there!"
    }
    
    for format_name, content in test_contents.items():
        result = module.process({
            "operation": "detect_format",
            "params": {"content": content}
        })
        
        if result["status"] == "success":
            detected_format = result["result"]
            print(f"✅ {format_name}: Detected as '{detected_format}'")
        else:
            print(f"❌ {format_name}: Detection failed - {result.get('error')}")
    
    print("\n" + "=" * 60)
    print("⏰ Testing Timestamp Parsing")
    print("-" * 30)
    
    # Test various timestamp formats
    timestamp_tests = [
        "12/25/2023 10:30:15",
        "2023-12-25 10:30:15",
        "12/25/2023 10:30:15 PM",
        "12/25/23 10:30:15",
        "invalid timestamp"
    ]
    
    for timestamp_str in timestamp_tests:
        result = module.process({
            "operation": "parse_timestamp",
            "params": {"timestamp_str": timestamp_str}
        })
        
        if result["status"] == "success":
            parsed_timestamp = result["result"]
            if parsed_timestamp:
                # Parse the ISO string back to datetime for display
                dt = datetime.fromisoformat(parsed_timestamp.replace('Z', '+00:00'))
                print(f"✅ '{timestamp_str}' → {dt.strftime('%Y-%m-%d %H:%M:%S')}")
            else:
                print(f"❌ '{timestamp_str}' → Could not parse")
        else:
            print(f"❌ '{timestamp_str}' → Error: {result.get('error')}")
    
    print("\n" + "=" * 60)
    print("🛡️ Testing Error Handling")
    print("-" * 30)
    
    # Test various error scenarios
    error_tests = [
        {
            "name": "Nonexistent file",
            "operation": "parse_chat_file",
            "params": {"file_path": "nonexistent_file.txt"}
        },
        {
            "name": "Invalid directory",
            "operation": "batch_parse",
            "params": {"directory_path": "nonexistent_directory"}
        },
        {
            "name": "Invalid operation",
            "operation": "invalid_operation",
            "params": {}
        },
        {
            "name": "Missing required params",
            "operation": "parse_chat_file",
            "params": {}
        }
    ]
    
    for test in error_tests:
        result = module.process({
            "operation": test["operation"],
            "params": test["params"]
        })
        
        if result["status"] == "error":
            print(f"✅ {test['name']}: Properly handled error")
            print(f"   Error: {result.get('error', 'Unknown error')}")
        else:
            print(f"⚠️  {test['name']}: Unexpected success")
    
    print("\n" + "=" * 60)
    print("📊 Testing Complex Chat File")
    print("-" * 30)
    
    # Create a complex chat file with mixed formats and edge cases
    complex_chat = """[12/25/2023 10:30:15] John: Merry Christmas everyone!
[12/25/2023 10:31:22] Sarah: Merry Christmas! 🎄
[12/25/2023 10:32:05] Mike: Happy holidays!

System: John joined the chat
System: Sarah joined the chat

[12/25/2023 10:33:18] John: How's everyone's day going?
[12/25/2023 10:34:45] Sarah: Great! Just finished wrapping presents
[12/25/2023 10:35:12] Mike: Same here, ready for the big day

[12/25/2023 10:36:30] John: What time is dinner?
[12/25/2023 10:37:15] Sarah: 6 PM sharp!
[12/25/2023 10:38:00] Mike: Can't wait!

System: Mike left the chat
System: Sarah left the chat

[12/25/2023 10:39:45] John: Thanks everyone, see you at dinner!"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write(complex_chat)
        test_file = f.name
    
    try:
        print(f"📄 Created complex test file: {test_file}")
        
        # Parse the complex chat file
        result = module.process({
            "operation": "parse_chat_file",
            "params": {"file_path": test_file}
        })
        
        if result["status"] == "success":
            parsed_data = result["result"]
            
            print("✅ Complex chat parsing successful!")
            print(f"📊 Statistics:")
            print(f"   - Total messages: {parsed_data['metadata']['total_messages']}")
            print(f"   - Format detected: {parsed_data['metadata']['format_detected']}")
            print(f"   - Unique users: {len(parsed_data['metadata']['unique_users'])}")
            print(f"   - Users: {', '.join(parsed_data['metadata']['unique_users'])}")
            
            # Analyze message types
            system_messages = [msg for msg in parsed_data['messages'] if msg.get('type') == 'system']
            user_messages = [msg for msg in parsed_data['messages'] if msg.get('type') != 'system']
            
            print(f"\n📈 Message Analysis:")
            print(f"   - User messages: {len(user_messages)}")
            print(f"   - System messages: {len(system_messages)}")
            print(f"   - Messages with timestamps: {len([m for m in parsed_data['messages'] if m.get('timestamp')])}")
            
            # Show message breakdown
            print(f"\n💬 Message Breakdown:")
            for i, message in enumerate(parsed_data['messages'], 1):
                timestamp = message.get('timestamp', 'No timestamp')
                username = message['username']
                text = message['message']
                msg_type = message.get('type', 'user')
                
                if msg_type == 'system':
                    print(f"   {i}. [SYSTEM] {text}")
                else:
                    print(f"   {i}. [{timestamp}] {username}: {text}")
            
            # Validate the complex data
            validation_result = module.process({
                "operation": "validate_data",
                "params": {"parsed_data": parsed_data}
            })
            
            if validation_result["status"] == "success":
                validation = validation_result["result"]
                print(f"\n🔍 Validation Results:")
                print(f"   - Is valid: {validation['is_valid']}")
                print(f"   - Total messages: {validation['stats']['total_messages']}")
                print(f"   - Messages with timestamp: {validation['stats']['messages_with_timestamp']}")
                print(f"   - Unique users: {validation['stats']['unique_users']}")
                print(f"   - Average message length: {validation['stats']['avg_message_length']:.1f} characters")
                
                if validation['warnings']:
                    print(f"   - Warnings: {len(validation['warnings'])}")
                    for warning in validation['warnings']:
                        print(f"     ⚠️  {warning}")
                
                if validation['errors']:
                    print(f"   - Errors: {len(validation['errors'])}")
                    for error in validation['errors']:
                        print(f"     ❌ {error}")
        
        else:
            print(f"❌ Complex chat parsing failed: {result.get('error', 'Unknown error')}")
    
    finally:
        os.unlink(test_file)
        print(f"\n🧹 Cleaned up test file")
    
    print("\n" + "=" * 60)
    print("✅ Example 3 completed successfully!")


if __name__ == "__main__":
    main() 