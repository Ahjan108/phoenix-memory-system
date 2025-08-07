#!/usr/bin/env python3
"""
DF-02 Module Tests
Phoenix Memory System - Text Chat Importer Tests
"""

import unittest
import tempfile
import os
import json
from datetime import datetime
from pathlib import Path

from df_02 import ChatImporter, generate_test_data
from module import Module


class TestChatImporter(unittest.TestCase):
    """Test ChatImporter class functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.importer = ChatImporter()
        self.test_data = generate_test_data()
    
    def test_01_initialization(self):
        """Test ChatImporter initialization"""
        importer = ChatImporter()
        self.assertIsNotNone(importer)
        self.assertEqual(importer.supported_formats, ['whatsapp', 'telegram', 'discord', 'generic'])
        self.assertEqual(importer.default_format, 'generic')
    
    def test_02_initialization_with_config(self):
        """Test ChatImporter initialization with config"""
        config = {'default_format': 'whatsapp'}
        importer = ChatImporter(config)
        self.assertEqual(importer.default_format, 'whatsapp')
    
    def test_03_detect_whatsapp_format(self):
        """Test WhatsApp format detection"""
        content = "[12/25/2023 10:30:15] John: Hello!"
        format_type = self.importer.detect_format(content)
        self.assertEqual(format_type, 'whatsapp')
    
    def test_04_detect_telegram_format(self):
        """Test Telegram format detection"""
        content = "[2023-12-25 10:30:15] Alice: Hello!\n[2023-12-25 10:31:22] Bob: forwarded message"
        format_type = self.importer.detect_format(content)
        self.assertEqual(format_type, 'telegram')
    
    def test_05_detect_discord_format(self):
        """Test Discord format detection"""
        content = "[12/25/2023 10:30:15] User#1234: Hello!"
        format_type = self.importer.detect_format(content)
        self.assertEqual(format_type, 'discord')
    
    def test_06_detect_generic_format(self):
        """Test generic format detection"""
        content = "John: Hello!\nSarah: Hi there!"
        format_type = self.importer.detect_format(content)
        self.assertEqual(format_type, 'generic')
    
    def test_07_parse_timestamp_standard(self):
        """Test timestamp parsing with standard format"""
        timestamp_str = "12/25/2023 10:30:15"
        result = self.importer.parse_timestamp(timestamp_str)
        self.assertIsInstance(result, datetime)
        self.assertEqual(result.year, 2023)
        self.assertEqual(result.month, 12)
        self.assertEqual(result.day, 25)
    
    def test_08_parse_timestamp_iso(self):
        """Test timestamp parsing with ISO format"""
        timestamp_str = "2023-12-25 10:30:15"
        result = self.importer.parse_timestamp(timestamp_str)
        self.assertIsInstance(result, datetime)
        self.assertEqual(result.year, 2023)
    
    def test_09_parse_timestamp_12h(self):
        """Test timestamp parsing with 12-hour format"""
        timestamp_str = "12/25/2023 10:30:15 PM"
        result = self.importer.parse_timestamp(timestamp_str)
        self.assertIsInstance(result, datetime)
        self.assertEqual(result.hour, 22)  # 10 PM = 22
    
    def test_10_parse_timestamp_invalid(self):
        """Test timestamp parsing with invalid format"""
        timestamp_str = "invalid timestamp"
        result = self.importer.parse_timestamp(timestamp_str)
        self.assertIsNone(result)
    
    def test_11_extract_whatsapp_message(self):
        """Test WhatsApp message extraction"""
        line = "[12/25/2023 10:30:15] John: Hello everyone!"
        result = self.importer.extract_message_info(line, 'whatsapp')
        self.assertIsNotNone(result)
        self.assertEqual(result['username'], 'John')
        self.assertEqual(result['message'], 'Hello everyone!')
        self.assertEqual(result['format'], 'whatsapp')
    
    def test_12_extract_telegram_message(self):
        """Test Telegram message extraction"""
        line = "[2023-12-25 10:30:15] Alice: Hello!"
        result = self.importer.extract_message_info(line, 'telegram')
        self.assertIsNotNone(result)
        self.assertEqual(result['username'], 'Alice')
        self.assertEqual(result['message'], 'Hello!')
        self.assertEqual(result['format'], 'telegram')
    
    def test_13_extract_discord_message(self):
        """Test Discord message extraction"""
        line = "[12/25/2023 10:30:15] User#1234: Hello Discord!"
        result = self.importer.extract_message_info(line, 'discord')
        self.assertIsNotNone(result)
        self.assertEqual(result['username'], 'User#1234')
        self.assertEqual(result['message'], 'Hello Discord!')
        self.assertEqual(result['format'], 'discord')
    
    def test_14_extract_generic_message(self):
        """Test generic message extraction"""
        line = "John: Hello!"
        result = self.importer.extract_message_info(line, 'generic')
        self.assertIsNotNone(result)
        self.assertEqual(result['username'], 'John')
        self.assertEqual(result['message'], 'Hello!')
        self.assertEqual(result['format'], 'generic')
    
    def test_15_extract_generic_message_with_email(self):
        """Test generic message extraction with email"""
        line = "John <john@example.com> Hello!"
        result = self.importer.extract_message_info(line, 'generic')
        self.assertIsNotNone(result)
        self.assertEqual(result['username'], 'John')
        self.assertEqual(result['message'], 'Hello!')
        self.assertEqual(result['email'], 'john@example.com')
    
    def test_16_extract_system_message(self):
        """Test system message extraction"""
        line = "System message here"
        result = self.importer.extract_message_info(line, 'generic')
        self.assertIsNotNone(result)
        self.assertEqual(result['username'], 'System')
        self.assertEqual(result['message'], 'System message here')
        self.assertEqual(result['type'], 'system')
    
    def test_17_parse_chat_file_whatsapp(self):
        """Test parsing WhatsApp chat file"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write(self.test_data[0]['content'])
            test_file = f.name
        
        try:
            result = self.importer.parse_chat_file(test_file, 'whatsapp')
            self.assertIn('metadata', result)
            self.assertIn('messages', result)
            self.assertEqual(len(result['messages']), 3)
            self.assertEqual(result['metadata']['format_detected'], 'whatsapp')
        finally:
            os.unlink(test_file)
    
    def test_18_parse_chat_file_telegram(self):
        """Test parsing Telegram chat file"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write(self.test_data[1]['content'])
            test_file = f.name
        
        try:
            result = self.importer.parse_chat_file(test_file, 'telegram')
            self.assertIn('metadata', result)
            self.assertIn('messages', result)
            self.assertEqual(len(result['messages']), 3)
            self.assertEqual(result['metadata']['format_detected'], 'telegram')
        finally:
            os.unlink(test_file)
    
    def test_19_parse_chat_file_discord(self):
        """Test parsing Discord chat file"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write(self.test_data[2]['content'])
            test_file = f.name
        
        try:
            result = self.importer.parse_chat_file(test_file, 'discord')
            self.assertIn('metadata', result)
            self.assertIn('messages', result)
            self.assertEqual(len(result['messages']), 3)
            self.assertEqual(result['metadata']['format_detected'], 'discord')
        finally:
            os.unlink(test_file)
    
    def test_20_parse_chat_file_auto_detect(self):
        """Test parsing chat file with auto format detection"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write(self.test_data[0]['content'])
            test_file = f.name
        
        try:
            result = self.importer.parse_chat_file(test_file)
            self.assertIn('metadata', result)
            self.assertIn('messages', result)
            self.assertIn('format_detected', result['metadata'])
        finally:
            os.unlink(test_file)
    
    def test_21_parse_chat_file_nonexistent(self):
        """Test parsing nonexistent file"""
        with self.assertRaises(ValueError):
            self.importer.parse_chat_file('nonexistent_file.txt')
    
    def test_22_batch_parse_directory(self):
        """Test batch parsing of directory"""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create test files
            for data in self.test_data[:2]:
                test_file = os.path.join(temp_dir, data['filename'])
                with open(test_file, 'w') as f:
                    f.write(data['content'])
            
            results = self.importer.batch_parse(temp_dir)
            self.assertEqual(len(results), 2)
            
            for result in results:
                self.assertIn('metadata', result)
                self.assertIn('messages', result)
    
    def test_23_batch_parse_with_output(self):
        """Test batch parsing with output file"""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create test files
            for data in self.test_data[:2]:
                test_file = os.path.join(temp_dir, data['filename'])
                with open(test_file, 'w') as f:
                    f.write(data['content'])
            
            output_file = os.path.join(temp_dir, 'output.json')
            results = self.importer.batch_parse(temp_dir, output_file)
            
            # Check output file was created
            self.assertTrue(os.path.exists(output_file))
            
            # Verify output file content
            with open(output_file, 'r') as f:
                saved_results = json.load(f)
                self.assertEqual(len(saved_results), 2)
    
    def test_24_batch_parse_nonexistent_directory(self):
        """Test batch parsing of nonexistent directory"""
        with self.assertRaises(ValueError):
            self.importer.batch_parse('nonexistent_directory')
    
    def test_25_validate_parsed_data_valid(self):
        """Test validation of valid parsed data"""
        parsed_data = {
            "metadata": {"file_path": "test.txt"},
            "messages": [
                {"username": "John", "message": "Hello", "timestamp": "2023-12-25T10:30:15"},
                {"username": "Sarah", "message": "Hi", "timestamp": "2023-12-25T10:31:00"}
            ]
        }
        
        result = self.importer.validate_parsed_data(parsed_data)
        self.assertTrue(result['is_valid'])
        self.assertEqual(result['stats']['total_messages'], 2)
        self.assertEqual(result['stats']['unique_users'], 2)
    
    def test_26_validate_parsed_data_invalid(self):
        """Test validation of invalid parsed data"""
        parsed_data = {
            "metadata": {"file_path": "test.txt"},
            "messages": [
                {"username": "John"},  # Missing message
                {"message": "Hi"}      # Missing username
            ]
        }
        
        result = self.importer.validate_parsed_data(parsed_data)
        self.assertFalse(result['is_valid'])
        self.assertGreater(len(result['errors']), 0)
    
    def test_27_validate_parsed_data_empty(self):
        """Test validation of empty parsed data"""
        parsed_data = {
            "metadata": {"file_path": "test.txt"},
            "messages": []
        }
        
        result = self.importer.validate_parsed_data(parsed_data)
        self.assertTrue(result['is_valid'])
        self.assertEqual(result['stats']['total_messages'], 0)
        self.assertEqual(result['stats']['unique_users'], 0)
    
    def test_28_generate_test_data(self):
        """Test test data generation"""
        test_data = generate_test_data()
        self.assertEqual(len(test_data), 3)
        
        for data in test_data:
            self.assertIn('filename', data)
            self.assertIn('content', data)
            self.assertTrue(data['filename'].endswith('.txt'))


class TestModule(unittest.TestCase):
    """Test Module class functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.module = Module()
    
    def test_29_module_initialization(self):
        """Test Module initialization"""
        self.assertEqual(self.module.name, "DF-02")
        self.assertEqual(self.module.version, "1.0.0")
        self.assertEqual(self.module.status, "ready")
        self.assertIsNotNone(self.module.chat_importer)
    
    def test_30_health_check(self):
        """Test module health check"""
        health = self.module.health_check()
        self.assertEqual(health['status'], 'healthy')
        self.assertEqual(health['module'], 'DF-02')
        self.assertEqual(health['version'], '1.0.0')
        self.assertIn('supported_formats', health)
    
    def test_31_process_parse_chat_file(self):
        """Test process method with parse_chat_file operation"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("[12/25/2023 10:30:15] John: Hello!")
            test_file = f.name
        
        try:
            result = self.module.process({
                "operation": "parse_chat_file",
                "params": {"file_path": test_file}
            })
            self.assertEqual(result['status'], 'success')
            self.assertIn('result', result)
        finally:
            os.unlink(test_file)
    
    def test_32_process_batch_parse(self):
        """Test process method with batch_parse operation"""
        with tempfile.TemporaryDirectory() as temp_dir:
            test_file = os.path.join(temp_dir, 'test.txt')
            with open(test_file, 'w') as f:
                f.write("[12/25/2023 10:30:15] John: Hello!")
            
            result = self.module.process({
                "operation": "batch_parse",
                "params": {"directory_path": temp_dir}
            })
            self.assertEqual(result['status'], 'success')
            self.assertIn('result', result)
    
    def test_33_process_validate_data(self):
        """Test process method with validate_data operation"""
        parsed_data = {
            "metadata": {"file_path": "test.txt"},
            "messages": [{"username": "John", "message": "Hello"}]
        }
        
        result = self.module.process({
            "operation": "validate_data",
            "params": {"parsed_data": parsed_data}
        })
        self.assertEqual(result['status'], 'success')
        self.assertIn('result', result)
    
    def test_34_process_detect_format(self):
        """Test process method with detect_format operation"""
        result = self.module.process({
            "operation": "detect_format",
            "params": {"content": "[12/25/2023 10:30:15] John: Hello!"}
        })
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['result'], 'whatsapp')
    
    def test_35_process_parse_timestamp(self):
        """Test process method with parse_timestamp operation"""
        result = self.module.process({
            "operation": "parse_timestamp",
            "params": {"timestamp_str": "12/25/2023 10:30:15"}
        })
        self.assertEqual(result['status'], 'success')
        self.assertIsNotNone(result['result'])
    
    def test_36_process_unknown_operation(self):
        """Test process method with unknown operation"""
        result = self.module.process({
            "operation": "unknown_operation",
            "params": {}
        })
        self.assertEqual(result['status'], 'error')
        self.assertIn('error', result)
    
    def test_37_get_schema(self):
        """Test get_schema method"""
        schema = self.module.get_schema()
        self.assertIn('input', schema)
        self.assertIn('output', schema)
        self.assertIn('properties', schema['input'])
        self.assertIn('properties', schema['output'])
    
    def test_38_module_test_method(self):
        """Test module test method"""
        test_result = self.module.test()
        self.assertIn('passed', test_result)
        self.assertIn('failed', test_result)
        self.assertIn('total', test_result)
        self.assertIn('test_results', test_result)
        
        # Should have at least 10 passing tests
        self.assertGreaterEqual(test_result['passed'], 10)
    
    def test_39_module_context_manager(self):
        """Test module context manager"""
        with Module() as module:
            self.assertEqual(module.status, 'ready')
        
        # Module should be closed after context exit
        self.assertEqual(module.status, 'closed')
    
    def test_40_module_close(self):
        """Test module close method"""
        module = Module()
        module.close()
        self.assertEqual(module.status, 'closed')


if __name__ == '__main__':
    # Run tests
    unittest.main(verbosity=2) 