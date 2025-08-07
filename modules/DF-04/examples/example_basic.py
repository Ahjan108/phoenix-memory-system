#!/usr/bin/env python3
"""
Basic Example: DF-04 Markdown Chat Importer
Phoenix Memory System

This example demonstrates basic usage of the Markdown Chat Importer module.
"""

import os
import sys
import tempfile

# Add the module path to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from df_04 import MarkdownChatImporter
from module import Module


def create_sample_markdown_files():
    """Create sample markdown files for testing"""
    sample_files = {}
    
    # Discord format sample
    discord_content = """# General
10:30 AM User1: Hello everyone! Welcome to our Discord server.
10:31 AM User2: Hi there! Thanks for the warm welcome.
10:32 AM User1: Here's some Python code I've been working on:
```python
def greet(name):
    return f"Hello, {name}!"

print(greet("World"))
```

# Development
10:35 AM Dev1: Working on the new authentication feature
10:36 AM Dev2: Great! Let me know when it's ready for testing
10:37 AM Dev1: Will do! Should be ready by tomorrow.
"""
    
    # Slack format sample
    slack_content = """[10:30 AM] alice: Morning everyone!
[10:31 AM] bob: Hey Alice, how's the project going?
[10:32 AM] alice: Pretty well! Just finished the database migration
[10:33 AM] charlie: That's awesome! Any issues with the migration?
[10:34 AM] alice: None so far, everything went smoothly
[10:35 AM] bob: Perfect! Let's deploy to staging then
"""
    
    # Create temporary files
    with tempfile.NamedTemporaryFile(mode='w', suffix='_discord.md', delete=False) as f:
        f.write(discord_content)
        sample_files['discord'] = f.name
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='_slack.md', delete=False) as f:
        f.write(slack_content)
        sample_files['slack'] = f.name
    
    return sample_files


def example_basic_parsing():
    """Demonstrate basic parsing functionality"""
    print("=== Basic Markdown Chat Parsing Example ===\n")
    
    # Create sample files
    sample_files = create_sample_markdown_files()
    
    try:
        # Initialize the importer
        importer = MarkdownChatImporter()
        print(f"Initialized importer with supported formats: {importer.supported_formats}\n")
        
        # Parse Discord format
        print("1. Parsing Discord format:")
        discord_result = importer.parse_markdown_chat_file(
            sample_files['discord'], 
            'discord_md'
        )
        
        print(f"   Format: {discord_result['format']}")
        print(f"   Total messages: {discord_result['total_messages']}")
        print(f"   Channels: {discord_result['channels']}")
        print(f"   First message: {discord_result['conversations'][0]['messages'][0]['content'][:50]}...")
        print()
        
        # Parse Slack format
        print("2. Parsing Slack format:")
        slack_result = importer.parse_markdown_chat_file(
            sample_files['slack'],
            'slack_md'
        )
        
        print(f"   Format: {slack_result['format']}")
        print(f"   Total messages: {slack_result['total_messages']}")
        print(f"   Channels: {slack_result['channels']}")
        print(f"   First message: {slack_result['conversations'][0]['messages'][0]['content'][:50]}...")
        print()
        
        # Demonstrate auto-detection
        print("3. Format auto-detection:")
        with open(sample_files['discord'], 'r') as f:
            discord_content = f.read()
        
        detected_format = importer.detect_format(discord_content)
        print(f"   Detected format for Discord content: {detected_format}")
        
        with open(sample_files['slack'], 'r') as f:
            slack_content = f.read()
        
        detected_format = importer.detect_format(slack_content)
        print(f"   Detected format for Slack content: {detected_format}")
        print()
        
        # Validate parsed data
        print("4. Data validation:")
        validation = importer.validate_parsed_data(discord_result)
        print(f"   Discord data valid: {validation['is_valid']}")
        print(f"   Validation errors: {len(validation['errors'])}")
        print(f"   Validation warnings: {len(validation['warnings'])}")
        print()
        
        # Convert to memory format
        print("5. Convert to memory format:")
        memory_items = importer.convert_to_memory_format(discord_result)
        print(f"   Generated {len(memory_items)} memory items")
        
        if memory_items:
            first_item = memory_items[0]
            print(f"   First item content: {first_item['content'][:50]}...")
            print(f"   First item type: {first_item['type']}")
            print(f"   First item source: {first_item['source']}")
            print(f"   First item author: {first_item['metadata']['author']}")
        
    finally:
        # Clean up temporary files
        for file_path in sample_files.values():
            if os.path.exists(file_path):
                os.unlink(file_path)


def example_standard_interface():
    """Demonstrate usage through the standard module interface"""
    print("\n=== Standard Module Interface Example ===\n")
    
    # Create sample file
    sample_content = """# General
10:30 AM User1: Hello from the standard interface!
10:31 AM User2: This is a test message with code:
```javascript
console.log("Hello, World!");
```
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
        f.write(sample_content)
        sample_file = f.name
    
    try:
        # Initialize module
        module = Module()
        
        # Check health
        health = module.health_check()
        print(f"1. Module health: {health['status']}")
        print(f"   Module name: {health['module']}")
        print(f"   Version: {health['version']}")
        print()
        
        # Parse file using standard interface
        print("2. Parse file through standard interface:")
        result = module.process({
            'operation': 'parse_markdown_chat_file',
            'params': {
                'file_path': sample_file,
                'format_type': 'discord_md'
            }
        })
        
        if result['status'] == 'success':
            parsed_data = result['result']
            print(f"   Successfully parsed {parsed_data['total_messages']} messages")
            print(f"   Format: {parsed_data['format']}")
            print()
            
            # Convert to memory format
            print("3. Convert to memory format:")
            conversion_result = module.process({
                'operation': 'convert_to_memory_format',
                'params': {
                    'parsed_data': parsed_data
                }
            })
            
            if conversion_result['status'] == 'success':
                memory_items = conversion_result['result']
                print(f"   Generated {len(memory_items)} memory items")
                
                # Show first item details
                if memory_items:
                    item = memory_items[0]
                    print(f"   Sample item:")
                    print(f"     Content: {item['content'][:50]}...")
                    print(f"     Type: {item['type']}")
                    print(f"     Author: {item['metadata']['author']}")
                    print(f"     Timestamp: {item['metadata']['timestamp']}")
            else:
                print(f"   Conversion failed: {conversion_result['error']}")
        else:
            print(f"   Parsing failed: {result['error']}")
    
    finally:
        # Clean up
        if os.path.exists(sample_file):
            os.unlink(sample_file)


def main():
    """Main example execution"""
    print("DF-04 Markdown Chat Importer - Basic Examples")
    print("=" * 50)
    
    try:
        # Run basic parsing example
        example_basic_parsing()
        
        # Run standard interface example
        example_standard_interface()
        
        print("\n=== Example completed successfully! ===")
        
    except Exception as e:
        print(f"\nError running examples: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()