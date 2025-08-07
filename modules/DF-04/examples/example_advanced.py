#!/usr/bin/env python3
"""
Advanced Example: DF-04 Markdown Chat Importer
Phoenix Memory System

This example demonstrates advanced features including batch processing,
error handling, and complex data validation.
"""

import os
import sys
import tempfile
import json
from pathlib import Path

# Add the module path to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from df_04 import MarkdownChatImporter, generate_test_data
from module import Module


def create_test_directory_with_multiple_formats():
    """Create a test directory with multiple markdown files of different formats"""
    test_dir = tempfile.mkdtemp()
    
    # Different format samples
    samples = {
        'discord_chat.md': """# General
10:30 AM Alice: Welcome to our Discord server!
10:31 AM Bob: Thanks! Excited to be here.
10:32 AM Charlie: Here's some Python code I'm working on:
```python
class ChatParser:
    def __init__(self, format_type):
        self.format_type = format_type
    
    def parse(self, content):
        return {"messages": content.split('\n')}
```

# Development
11:00 AM DevLead: Sprint planning meeting in 30 minutes
11:01 AM Developer1: I'll be there! Working on the API endpoints
11:02 AM Developer2: Same here, just finishing up the database migrations
""",
        
        'slack_export.md': """[09:00 AM] project_manager: Morning team! Daily standup in 15 minutes
[09:01 AM] frontend_dev: Good morning! I finished the user dashboard yesterday
[09:02 AM] backend_dev: Morning! API integration is 90% complete
[09:03 AM] qa_engineer: Hi all! Found a few minor bugs, will create tickets
[09:15 AM] project_manager: Great work everyone! Let's start the standup
[09:16 AM] frontend_dev: Yesterday I completed the responsive design for mobile
""",
        
        'telegram_log.md': """[09:30 AM] TeamLead: Remember we have the client presentation today
[09:31 AM] Designer: Yes! I've prepared all the mockups and prototypes
[09:32 AM] Developer: The demo environment is ready and tested
[09:33 AM] QA: All major bugs have been fixed, minor ones documented
[09:34 AM] TeamLead: Perfect! Meeting starts at 2 PM
""",
        
        'whatsapp_backup.md': """[1/15/2024, 10:30:45 AM] Sarah: Planning the team building event for next month
[1/15/2024, 10:31:22 AM] Mike: That sounds great! Any ideas for activities?
[1/15/2024, 10:32:15 AM] Sarah: Thinking escape room or bowling
[1/15/2024, 10:33:01 AM] Lisa: Both sound fun! I vote for escape room
[1/15/2024, 10:33:45 AM] Mike: Escape room it is! I'll look for venues
""",
        
        'generic_chat.md': """10:45 AM Moderator: Welcome everyone to today's webinar
10:46 AM Attendee1: Thank you for hosting this session
10:47 AM Presenter: I'll be sharing screen shortly to show the demo
10:48 AM Attendee2: Looking forward to seeing the new features
10:49 AM Presenter: Here's a code snippet I'll explain:
```sql
SELECT users.name, COUNT(orders.id) as order_count
FROM users 
LEFT JOIN orders ON users.id = orders.user_id
GROUP BY users.id
ORDER BY order_count DESC;
```
""",
        
        'malformed_chat.md': """This is not a properly formatted chat file.
It has some random text without proper timestamps or structure.
Just some plain markdown content that should be handled gracefully.
"""
    }
    
    # Write all sample files
    for filename, content in samples.items():
        file_path = os.path.join(test_dir, filename)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    return test_dir


def example_batch_processing():
    """Demonstrate batch processing of multiple markdown files"""
    print("=== Batch Processing Example ===\n")
    
    # Create test directory
    test_dir = create_test_directory_with_multiple_formats()
    
    try:
        importer = MarkdownChatImporter()
        
        print(f"Created test directory with markdown files: {test_dir}")
        print(f"Files in directory: {list(os.listdir(test_dir))}\n")
        
        # Perform batch processing
        print("1. Batch processing all markdown files:")
        batch_result = importer.batch_parse(test_dir)
        
        print(f"   Files processed: {batch_result['files_processed']}")
        print(f"   Files failed: {batch_result['files_failed']}")
        print(f"   Total messages extracted: {batch_result['total_messages']}")
        print(f"   Formats detected: {batch_result['formats_detected']}")
        
        if batch_result['errors']:
            print(f"   Errors encountered:")
            for error in batch_result['errors']:
                print(f"     - {error}")
        
        print()
        
        # Save batch results to file
        output_file = os.path.join(test_dir, 'batch_results.json')
        detailed_result = importer.batch_parse(test_dir, output_file)
        
        print(f"2. Batch results saved to: {output_file}")
        if os.path.exists(output_file):
            with open(output_file, 'r') as f:
                saved_data = json.load(f)
                print(f"   Saved data contains {len(saved_data)} keys")
        
    finally:
        # Clean up
        import shutil
        shutil.rmtree(test_dir)


def example_error_handling_and_validation():
    """Demonstrate robust error handling and data validation"""
    print("\n=== Error Handling and Validation Example ===\n")
    
    importer = MarkdownChatImporter()
    
    # Test with non-existent file
    print("1. Testing with non-existent file:")
    try:
        result = importer.parse_markdown_chat_file('nonexistent_file.md')
        print("   This shouldn't happen!")
    except FileNotFoundError as e:
        print(f"   ✓ Correctly caught FileNotFoundError: {e}")
    except Exception as e:
        print(f"   ✗ Unexpected error: {e}")
    
    # Test with malformed content
    print("\n2. Testing with malformed content:")
    malformed_content = "This is not a chat format at all!\nJust random text."
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
        f.write(malformed_content)
        malformed_file = f.name
    
    try:
        result = importer.parse_markdown_chat_file(malformed_file)
        print(f"   Parsed malformed content gracefully:")
        print(f"   Format: {result['format']}")
        print(f"   Messages found: {result['total_messages']}")
        
        # Validate the result
        validation = importer.validate_parsed_data(result)
        print(f"   Validation - Is valid: {validation['is_valid']}")
        print(f"   Validation errors: {validation['errors']}")
        print(f"   Validation warnings: {validation['warnings']}")
        
    finally:
        os.unlink(malformed_file)
    
    # Test validation with invalid data structure
    print("\n3. Testing validation with invalid data:")
    invalid_data = {
        'format': 'unknown_format',
        'conversations': [
            {'messages': []}  # Missing required fields
        ]
        # Missing total_messages
    }
    
    validation = importer.validate_parsed_data(invalid_data)
    print(f"   Is valid: {validation['is_valid']}")
    print(f"   Errors found:")
    for error in validation['errors']:
        print(f"     - {error}")
    print(f"   Warnings found:")
    for warning in validation['warnings']:
        print(f"     - {warning}")


def example_advanced_features():
    """Demonstrate advanced features like custom configuration and format detection"""
    print("\n=== Advanced Features Example ===\n")
    
    # Custom configuration
    custom_config = {
        "default_format": "slack_md",
        "debug_mode": True
    }
    
    importer = MarkdownChatImporter(config=custom_config)
    print(f"1. Initialized with custom config: {custom_config}")
    print(f"   Default format: {importer.default_format}")
    print()
    
    # Test format detection with various samples
    print("2. Format detection tests:")
    test_samples = [
        ("# General\n10:30 AM User: Hello", "Discord format"),
        ("[10:30 AM] user: Hello", "Slack format"),
        ("[1/1/2024, 10:30:45 AM] User: Hello", "WhatsApp format"),
        ("10:30 AM User: Hello", "Generic format"),
        ("Random text without format", "Generic format (fallback)")
    ]
    
    for sample, description in test_samples:
        detected = importer.detect_format(sample)
        print(f"   {description}: {detected}")
    
    # Test code block extraction
    print("\n3. Code block extraction:")
    text_with_code = """Here's some code:
```python
def hello_world():
    print("Hello, World!")
    return True
```

And here's some SQL:
```sql
SELECT * FROM users WHERE active = 1;
```

And some JavaScript:
```javascript
function greet(name) {
    return `Hello, ${name}!`;
}
```"""
    
    code_blocks = importer._extract_code_blocks(text_with_code)
    print(f"   Found {len(code_blocks)} code blocks:")
    for i, block in enumerate(code_blocks, 1):
        print(f"     Block {i}: {block['language']} ({len(block['code'])} chars)")
        print(f"       Preview: {block['code'][:50]}...")


def example_integration_workflow():
    """Demonstrate a complete integration workflow"""
    print("\n=== Complete Integration Workflow ===\n")
    
    # Generate test data
    importer = MarkdownChatImporter()
    test_files = generate_test_data(importer, 3)
    
    print(f"1. Generated {len(test_files)} test files")
    
    try:
        all_memory_items = []
        
        # Process each file
        for i, file_path in enumerate(test_files, 1):
            print(f"\n2.{i} Processing file {i}: {os.path.basename(file_path)}")
            
            # Parse the file
            result = importer.parse_markdown_chat_file(file_path)
            print(f"     Format: {result['format']}")
            print(f"     Messages: {result['total_messages']}")
            
            # Validate
            validation = importer.validate_parsed_data(result)
            if validation['is_valid']:
                print(f"     ✓ Validation passed")
                
                # Convert to memory format
                memory_items = importer.convert_to_memory_format(result)
                all_memory_items.extend(memory_items)
                print(f"     ✓ Generated {len(memory_items)} memory items")
            else:
                print(f"     ✗ Validation failed: {validation['errors']}")
        
        print(f"\n3. Integration summary:")
        print(f"   Total memory items created: {len(all_memory_items)}")
        print(f"   Unique authors: {len(set(item['metadata']['author'] for item in all_memory_items))}")
        print(f"   Items with code blocks: {sum(1 for item in all_memory_items if item['metadata']['code_blocks'])}")
        
        # Show sample memory item
        if all_memory_items:
            sample = all_memory_items[0]
            print(f"\n4. Sample memory item structure:")
            print(f"   Content: {sample['content'][:50]}...")
            print(f"   Type: {sample['type']}")
            print(f"   Source: {sample['source']}")
            print(f"   Tags: {sample['tags']}")
            print(f"   Confidence: {sample['confidence']}")
            print(f"   Metadata keys: {list(sample['metadata'].keys())}")
    
    finally:
        # Clean up test files
        for file_path in test_files:
            if os.path.exists(file_path):
                os.unlink(file_path)


def main():
    """Main example execution"""
    print("DF-04 Markdown Chat Importer - Advanced Examples")
    print("=" * 55)
    
    try:
        # Run all advanced examples
        example_batch_processing()
        example_error_handling_and_validation()
        example_advanced_features()
        example_integration_workflow()
        
        print("\n=== All advanced examples completed successfully! ===")
        
    except Exception as e:
        print(f"\nError running advanced examples: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()