#!/usr/bin/env python3
"""
DF-02 Example 1: Basic Chat File Parsing
Demonstrates how to parse a single chat file and extract structured data.
"""

import json
import tempfile
import os
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from module import Module


def main():
    """Example 1: Basic chat file parsing"""
    print("🚀 DF-02 Example 1: Basic Chat File Parsing")
    print("=" * 50)
    
    # Initialize the module
    module = Module()
    
    # Create a sample WhatsApp chat file
    chat_content = """[12/25/2023 10:30:15] John: Merry Christmas everyone!
[12/25/2023 10:31:22] Sarah: Merry Christmas! 🎄
[12/25/2023 10:32:05] Mike: Happy holidays!
[12/25/2023 10:33:18] John: How's everyone's day going?
[12/25/2023 10:34:45] Sarah: Great! Just finished wrapping presents
[12/25/2023 10:35:12] Mike: Same here, ready for the big day"""
    
    # Create temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write(chat_content)
        test_file = f.name
    
    try:
        print(f"📁 Created test file: {test_file}")
        print(f"📄 File content:\n{chat_content}")
        print("\n" + "=" * 50)
        
        # Parse the chat file
        print("🔍 Parsing chat file...")
        result = module.process({
            "operation": "parse_chat_file",
            "params": {"file_path": test_file}
        })
        
        if result["status"] == "success":
            parsed_data = result["result"]
            
            print("✅ Parsing successful!")
            print(f"📊 Metadata:")
            print(f"   - File path: {parsed_data['metadata']['file_path']}")
            print(f"   - Format detected: {parsed_data['metadata']['format_detected']}")
            print(f"   - Total messages: {parsed_data['metadata']['total_messages']}")
            print(f"   - Unique users: {len(parsed_data['metadata']['unique_users'])}")
            print(f"   - Users: {', '.join(parsed_data['metadata']['unique_users'])}")
            
            print(f"\n💬 Messages:")
            for i, message in enumerate(parsed_data['messages'], 1):
                timestamp = message.get('timestamp', 'No timestamp')
                username = message['username']
                text = message['message']
                print(f"   {i}. [{timestamp}] {username}: {text}")
            
            # Validate the parsed data
            print(f"\n🔍 Validating parsed data...")
            validation_result = module.process({
                "operation": "validate_data",
                "params": {"parsed_data": parsed_data}
            })
            
            if validation_result["status"] == "success":
                validation = validation_result["result"]
                print(f"✅ Validation successful!")
                print(f"   - Is valid: {validation['is_valid']}")
                print(f"   - Total messages: {validation['stats']['total_messages']}")
                print(f"   - Messages with timestamp: {validation['stats']['messages_with_timestamp']}")
                print(f"   - Unique users: {validation['stats']['unique_users']}")
                print(f"   - Average message length: {validation['stats']['avg_message_length']:.1f} characters")
            
        else:
            print(f"❌ Parsing failed: {result.get('error', 'Unknown error')}")
    
    finally:
        # Clean up
        os.unlink(test_file)
        print(f"\n🧹 Cleaned up test file")
    
    print("\n" + "=" * 50)
    print("✅ Example 1 completed successfully!")


if __name__ == "__main__":
    main() 