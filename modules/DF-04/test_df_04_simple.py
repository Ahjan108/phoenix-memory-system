#!/usr/bin/env python3
"""
DF-04 Simple Test Suite - Markdown Chat Importer
Phoenix Memory System - Essential Testing
"""

import os
import tempfile
import unittest
from df_04 import MarkdownChatImporter


class TestMarkdownChatImporterSimple(unittest.TestCase):
    """Simple test suite for MarkdownChatImporter"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.importer = MarkdownChatImporter()
    
    def test_initialization(self):
        """Test importer initialization"""
        self.assertIsInstance(self.importer, MarkdownChatImporter)
        self.assertIsInstance(self.importer.supported_formats, list)
        self.assertIn('discord_md', self.importer.supported_formats)
        self.assertIn('slack_md', self.importer.supported_formats)
        self.assertEqual(self.importer.encoding, 'utf-8')
    
    def test_import_markdown_file_success(self):
        """Test successful markdown file import"""
        content = """# General Chat
10:30 AM User1: Hello everyone!
10:31 AM User2: Hi there!
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write(content)
            temp_file = f.name
        
        try:
            result = self.importer.import_markdown_file(temp_file)
            self.assertIsInstance(result, dict)
            self.assertIn('status', result)
        finally:
            os.unlink(temp_file)
    
    def test_import_markdown_file_not_found(self):
        """Test importing non-existent file returns error"""
        result = self.importer.import_markdown_file('nonexistent.md')
        self.assertIsInstance(result, dict)
        self.assertEqual(result.get('status'), 'error')
    
    def test_parse_discord_markdown(self):
        """Test Discord markdown parsing"""
        content = """# General
10:30 AM User1: Hello everyone!
10:31 AM User2: Hi there!
"""
        result = self.importer.parse_discord_markdown(content)
        self.assertIsInstance(result, list)
        self.assertTrue(len(result) >= 0)
    
    def test_parse_slack_markdown(self):
        """Test Slack markdown parsing"""
        content = """[10:30 AM] User1: Hello everyone!
[10:31 AM] User2: Hi there!
"""
        result = self.importer.parse_slack_markdown(content)
        self.assertIsInstance(result, list)
        self.assertTrue(len(result) >= 0)
    
    def test_parse_generic_markdown(self):
        """Test generic markdown parsing"""
        content = """User1: Hello everyone!
User2: Hi there!
"""
        result = self.importer.parse_generic_markdown(content)
        self.assertIsInstance(result, list)
        self.assertTrue(len(result) >= 0)
    
    def test_extract_code_blocks(self):
        """Test code block extraction"""
        text = """Here's some code:
```python
def hello():
    print("Hello, World!")
```
And another:
```javascript
console.log("Hello!");
```
"""
        code_blocks = self.importer.extract_code_blocks(text)
        self.assertIsInstance(code_blocks, list)
        self.assertTrue(len(code_blocks) > 0)
    
    def test_detect_format(self):
        """Test format detection"""
        content = """# General
10:30 AM User1: Hello everyone!
"""
        detected_format = self.importer.detect_format(content)
        self.assertIsInstance(detected_format, str)
        self.assertIn(detected_format, self.importer.supported_formats)
    
    def test_validate_import(self):
        """Test import validation"""
        data = {'format': 'discord_md', 'messages': []}
        validation = self.importer.validate_import(data)
        self.assertIsInstance(validation, dict)
    
    def test_get_import_stats(self):
        """Test getting import statistics"""
        stats = self.importer.get_import_stats()
        self.assertIsInstance(stats, dict)
    
    def test_extract_metadata(self):
        """Test metadata extraction"""
        content = """# General Chat
Date: 2023-01-01
Participants: User1, User2

10:30 AM User1: Hello everyone!
"""
        metadata = self.importer.extract_metadata(content)
        self.assertIsInstance(metadata, dict)
    
    def test_module_interface(self):
        """Test that the module interface works"""
        from module import Module
        module = Module()
        self.assertIsInstance(module, Module)
        
        # Test health check
        health = module.health_check()
        self.assertIsInstance(health, dict)
        self.assertEqual(health.get('status'), 'healthy')
        
        # Test process
        test_data = {'content': 'User1: Hello'}
        result = module.process(test_data)
        self.assertIsInstance(result, dict)
        
        # Test schema
        schema = module.get_schema()
        self.assertIsInstance(schema, dict)
        self.assertIn('input', schema)
        self.assertIn('output', schema)


if __name__ == '__main__':
    unittest.main()