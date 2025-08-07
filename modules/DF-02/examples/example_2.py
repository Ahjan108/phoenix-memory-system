#!/usr/bin/env python3
"""
DF-02 Example 2: Batch Processing Multiple Chat Files
Demonstrates how to process multiple chat files in a directory and save results.
"""

import json
import tempfile
import os
from pathlib import Path
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from module import Module


def main():
    """Example 2: Batch processing multiple chat files"""
    print("🚀 DF-02 Example 2: Batch Processing Multiple Chat Files")
    print("=" * 60)
    
    # Initialize the module
    module = Module()
    
    # Create sample chat files with different formats
    chat_files = {
        "whatsapp_chat.txt": """[12/25/2023 10:30:15] John: Merry Christmas everyone!
[12/25/2023 10:31:22] Sarah: Merry Christmas! 🎄
[12/25/2023 10:32:05] Mike: Happy holidays!""",
        
        "telegram_chat.txt": """[2023-12-25 10:30:15] Alice: Hello everyone!
[2023-12-25 10:31:22] Bob: Hi Alice!
[2023-12-25 10:32:05] Charlie: How's everyone doing?
[2023-12-25 10:33:18] Alice: Great! Just checking in""",
        
        "discord_chat.txt": """[12/25/2023 10:30:15] User#1234: Hello Discord!
[12/25/2023 10:31:22] Admin#5678: Welcome!
[12/25/2023 10:32:05] Mod#9999: Great to see you!
[12/25/2023 10:33:18] User#1234: Thanks everyone!""",
        
        "generic_chat.txt": """John: Hello there!
Sarah: Hi John, how are you?
Mike: Hey everyone!
John: Doing great, thanks for asking!"""
    }
    
    # Create temporary directory and files
    with tempfile.TemporaryDirectory() as temp_dir:
        print(f"📁 Created temporary directory: {temp_dir}")
        
        # Create all chat files
        for filename, content in chat_files.items():
            file_path = os.path.join(temp_dir, filename)
            with open(file_path, 'w') as f:
                f.write(content)
            print(f"   📄 Created: {filename}")
        
        print(f"\n📊 Processing {len(chat_files)} chat files...")
        print("=" * 60)
        
        # Process all files in the directory
        result = module.process({
            "operation": "batch_parse",
            "params": {
                "directory_path": temp_dir,
                "output_file": os.path.join(temp_dir, "batch_results.json")
            }
        })
        
        if result["status"] == "success":
            batch_results = result["result"]
            
            print("✅ Batch processing successful!")
            print(f"📊 Processed {len(batch_results)} files")
            
            # Display results for each file
            for i, file_result in enumerate(batch_results, 1):
                metadata = file_result['metadata']
                messages = file_result['messages']
                
                print(f"\n📄 File {i}: {os.path.basename(metadata['file_path'])}")
                print(f"   - Format: {metadata['format_detected']}")
                print(f"   - Messages: {metadata['total_messages']}")
                print(f"   - Users: {', '.join(metadata['unique_users'])}")
                print(f"   - File size: {metadata['file_size']} bytes")
                
                # Show first few messages
                print(f"   - Sample messages:")
                for j, msg in enumerate(messages[:3], 1):
                    timestamp = msg.get('timestamp', 'No timestamp')
                    username = msg['username']
                    text = msg['message'][:50] + "..." if len(msg['message']) > 50 else msg['message']
                    print(f"     {j}. [{timestamp}] {username}: {text}")
                
                if len(messages) > 3:
                    print(f"     ... and {len(messages) - 3} more messages")
            
            # Check if output file was created
            output_file = os.path.join(temp_dir, "batch_results.json")
            if os.path.exists(output_file):
                print(f"\n💾 Results saved to: {output_file}")
                
                # Load and display summary from saved file
                with open(output_file, 'r') as f:
                    saved_results = json.load(f)
                
                total_messages = sum(len(r['messages']) for r in saved_results)
                total_users = set()
                for result in saved_results:
                    total_users.update(result['metadata']['unique_users'])
                
                print(f"📈 Summary:")
                print(f"   - Total files processed: {len(saved_results)}")
                print(f"   - Total messages: {total_messages}")
                print(f"   - Total unique users: {len(total_users)}")
                print(f"   - Users: {', '.join(sorted(total_users))}")
            
            # Validate each file's data
            print(f"\n🔍 Validating all parsed data...")
            validation_summary = {
                'valid_files': 0,
                'invalid_files': 0,
                'total_messages': 0,
                'total_users': set()
            }
            
            for file_result in batch_results:
                validation_result = module.process({
                    "operation": "validate_data",
                    "params": {"parsed_data": file_result}
                })
                
                if validation_result["status"] == "success":
                    validation = validation_result["result"]
                    if validation['is_valid']:
                        validation_summary['valid_files'] += 1
                        validation_summary['total_messages'] += validation['stats']['total_messages']
                        validation_summary['total_users'].update(file_result['metadata']['unique_users'])
                    else:
                        validation_summary['invalid_files'] += 1
                        print(f"   ⚠️  Validation errors in {os.path.basename(file_result['metadata']['file_path'])}:")
                        for error in validation['errors']:
                            print(f"      - {error}")
            
            print(f"✅ Validation complete!")
            print(f"   - Valid files: {validation_summary['valid_files']}")
            print(f"   - Invalid files: {validation_summary['invalid_files']}")
            print(f"   - Total messages: {validation_summary['total_messages']}")
            print(f"   - Total unique users: {len(validation_summary['total_users'])}")
        
        else:
            print(f"❌ Batch processing failed: {result.get('error', 'Unknown error')}")
    
    print("\n" + "=" * 60)
    print("✅ Example 2 completed successfully!")


if __name__ == "__main__":
    main() 