#!/usr/bin/env python3
"""
DF-04 Test Suite
Phoenix Memory System - Markdown Chat Importer Tests
"""

import unittest
import tempfile
import os

from df_04 import MarkdownChatImporter, generate_test_data
from module import Module


class TestMarkdownChatImporter(unittest.TestCase):
    """Test the core MarkdownChatImporter class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.importer = MarkdownChatImporter()
        self.test_data = generate_test_data()
    
    def test_initialization(self):
        """Test importer initialization"""
        self.assertIsNotNone(self.importer)
        self.assertIsInstance(self.importer.supported_formats, list)
    
    def test_detect_format(self):
        """Test format detection"""
        format_type = self.importer.detect_format(self.test_data['discord_md'])
        self.assertIn(format_type, self.importer.supported_formats)
    
    def test_import_markdown_data(self):
        """Test markdown data import"""
        result = self.importer.import_markdown_data(self.test_data['discord_md'])
        self.assertEqual(result['status'], 'success')
    
    def test_extract_code_blocks(self):
        """Test code block extraction"""
        code_blocks = self.importer.extract_code_blocks(self.test_data['discord_md'])
        self.assertIsInstance(code_blocks, list)
    
    def test_get_stats(self):
        """Test statistics"""
        stats = self.importer.get_import_stats()
        self.assertIsInstance(stats, dict)


class TestModule(unittest.TestCase):
    """Test the Module interface"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.module = Module()
    
    def test_initialization(self):
        """Test module initialization"""
        self.assertEqual(self.module.name, "DF-04")
        self.assertEqual(self.module.version, "1.0.0")
    
    def test_health_check(self):
        """Test health check functionality"""
        health = self.module.health_check()
        self.assertIn('status', health)
    
    def test_process_operations(self):
        """Test processing operations"""
        test_data = generate_test_data()
        
        # Test import
        result = self.module.process({
            "operation": "import_markdown_data",
            "params": {"markdown_data": test_data['discord_md']}
        })
        self.assertEqual(result['status'], 'success')
        
        # Test format detection
        result = self.module.process({
            "operation": "detect_format",
            "params": {"markdown_data": test_data['slack_md']}
        })
        self.assertEqual(result['status'], 'success')
    
    def test_schema(self):
        """Test schema generation"""
        schema = self.module.get_schema()
        self.assertIn('input', schema)
        self.assertIn('output', schema)
    
    def test_test_method(self):
        """Test the test method"""
        result = self.module.test()
        self.assertIn('passed', result)
        self.assertIn('failed', result)


if __name__ == '__main__':
    unittest.main(verbosity=2)