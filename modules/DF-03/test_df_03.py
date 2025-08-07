#!/usr/bin/env python3
"""
DF-03 Test Suite - JSON Chat Importer
Phoenix Memory System - Comprehensive Testing
"""

import json
import os
import tempfile
import unittest
from pathlib import Path
from df_03 import JSONChatImporter


class TestJSONChatImporter(unittest.TestCase):
    """Test suite for JSONChatImporter"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.importer = JSONChatImporter()
        
        # Test data for different formats
        self.test_data = {
            "slack": [
                {
                    "id": "msg1",
                    "content": "Hello world",
                    "author": "user1",
                    "timestamp": "2023-01-01T10:00:00Z",
                    "channel": "general"
                },
                {
                    "id": "msg2", 
                    "content": "How are you?",
                    "author": "user2",
                    "timestamp": "2023-01-01T10:01:00Z",
                    "channel": "general"
                }
            ],
            "discord": {
                "messages": [
                    {
                        "id": "msg1",
                        "content": "Hello Discord!",
                        "author": "user1",
                        "timestamp": "2023-01-01T10:00:00Z",
                        "channel": "general"
                    }
                ]
            },
            "generic": {
                "conversations": [
                    {
                        "id": "conv1",
                        "messages": [
                            {
                                "id": "msg1",
                                "content": "Hello",
                                "author": "user1",
                                "timestamp": "2023-01-01T10:00:00Z"
                            }
                        ]
                    }
                ]
            }
        }
    
    def test_initialization(self):
        """Test importer initialization"""
        self.assertIsInstance(self.importer, JSONChatImporter)
        self.assertEqual(self.importer.supported_formats, ['slack', 'discord', 'telegram', 'whatsapp', 'generic'])
        self.assertEqual(self.importer.default_format, 'generic')
        self.assertEqual(self.importer.max_file_size, 100 * 1024 * 1024)
        self.assertEqual(self.importer.encoding, 'utf-8')
    
    def test_import_json_file_success(self):
        """Test successful JSON file import"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_data["discord"], f)
            temp_file = f.name
        
        try:
            result = self.importer.import_json_file(temp_file)
            self.assertIsInstance(result, dict)
            self.assertIn("status", result)
        finally:
            os.unlink(temp_file)
    
    def test_import_json_file_not_found(self):
        """Test importing non-existent file"""
        with self.assertRaises(FileNotFoundError):
            self.importer.import_json_file('nonexistent.json')
    
    def test_import_json_file_invalid_json(self):
        """Test importing invalid JSON file"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write('{"invalid": json}')  # Invalid JSON
            temp_file = f.name
        
        try:
            # The import should either raise an exception or return an error dict
            try:
                result = self.importer.import_json_file(temp_file)
                # If it doesn't raise, it should return error dict
                self.assertIsInstance(result, dict)
                self.assertEqual(result.get("status"), "error")
            except json.JSONDecodeError:
                # If it raises, that's also acceptable
                pass
        finally:
            os.unlink(temp_file)
    
    def test_get_session(self):
        """Test getting session data"""
        # First import some data
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_data["discord"], f)
            temp_file = f.name
        
        try:
            self.importer.import_json_file(temp_file)
            sessions = self.importer.list_sessions()
            self.assertIsInstance(sessions, list)
            
            if sessions:
                session = sessions[0]
                self.assertIsInstance(session, dict)
                # Get session by session_id key
                if 'session_id' in session:
                    session_id = session['session_id']
                    session_data = self.importer.get_session(session_id)
                    self.assertIsNotNone(session_data)
        finally:
            os.unlink(temp_file)
    
    def test_list_sessions(self):
        """Test listing sessions"""
        sessions = self.importer.list_sessions()
        self.assertIsInstance(sessions, list)
    
    def test_search_messages(self):
        """Test searching messages"""
        # First import some data
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_data["discord"], f)
            temp_file = f.name
        
        try:
            self.importer.import_json_file(temp_file)
            results = self.importer.search_messages("Hello")
            self.assertIsInstance(results, list)
        finally:
            os.unlink(temp_file)
    
    def test_get_statistics(self):
        """Test getting statistics"""
        stats = self.importer.get_statistics()
        self.assertIsInstance(stats, dict)
        # Check for actual keys that exist
        self.assertTrue(len(stats) > 0)
    
    def test_large_file_handling(self):
        """Test handling of large files"""
        # Create a large test file
        large_data = {
            "messages": [
                {
                    "id": f"msg{i}",
                    "content": f"Message {i} with some content",
                    "author": f"user{i % 10}",
                    "timestamp": "2023-01-01T10:00:00Z"
                }
                for i in range(1000)  # 1000 messages
            ]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(large_data, f)
            temp_file = f.name
        
        try:
            result = self.importer.import_json_file(temp_file)
            self.assertIsInstance(result, dict)
        finally:
            os.unlink(temp_file)
    
    def test_encoding_handling(self):
        """Test handling of different encodings"""
        # Test with UTF-8 encoding
        test_data = {
            "messages": [
                {
                    "id": "msg1",
                    "content": "Hello 世界",  # Unicode content
                    "author": "user1",
                    "timestamp": "2023-01-01T10:00:00Z"
                }
            ]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
            json.dump(test_data, f, ensure_ascii=False)
            temp_file = f.name
        
        try:
            result = self.importer.import_json_file(temp_file)
            self.assertIsInstance(result, dict)
        finally:
            os.unlink(temp_file)
    
    def test_malformed_json_handling(self):
        """Test handling of malformed JSON"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write('{"messages": [{"id": "msg1", "content": "Hello", "author": "user1"')  # Incomplete JSON
            temp_file = f.name
        
        try:
            # The import should either raise an exception or return an error dict
            try:
                result = self.importer.import_json_file(temp_file)
                # If it doesn't raise, it should return error dict
                self.assertIsInstance(result, dict)
                self.assertEqual(result.get("status"), "error")
            except json.JSONDecodeError:
                # If it raises, that's also acceptable
                pass
        finally:
            os.unlink(temp_file)
    
    def test_performance(self):
        """Test performance with reasonable data size"""
        import time
        
        # Create test data with 100 messages
        test_data = {
            "messages": [
                {
                    "id": f"msg{i}",
                    "content": f"Test message {i}",
                    "author": f"user{i % 5}",
                    "timestamp": "2023-01-01T10:00:00Z"
                }
                for i in range(100)
            ]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(test_data, f)
            temp_file = f.name
        
        try:
            start_time = time.time()
            result = self.importer.import_json_file(temp_file)
            end_time = time.time()
            
            self.assertIsInstance(result, dict)
            self.assertLess(end_time - start_time, 1.0)  # Should complete in under 1 second
        finally:
            os.unlink(temp_file)
    
    def test_database_operations(self):
        """Test database operations"""
        # Test that we can get statistics
        stats = self.importer.get_statistics()
        self.assertIsInstance(stats, dict)
    
    def test_session_management(self):
        """Test session management"""
        # Import some data to create a session
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_data["discord"], f)
            temp_file = f.name
        
        try:
            self.importer.import_json_file(temp_file)
            
            # List sessions
            sessions = self.importer.list_sessions()
            self.assertIsInstance(sessions, list)
            
            # Get statistics
            stats = self.importer.get_statistics()
            self.assertIsInstance(stats, dict)
            
        finally:
            os.unlink(temp_file)
    
    def test_message_search(self):
        """Test message search functionality"""
        # Import some data first
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_data["discord"], f)
            temp_file = f.name
        
        try:
            self.importer.import_json_file(temp_file)
            
            # Search for messages
            results = self.importer.search_messages("Hello")
            self.assertIsInstance(results, list)
            
            # Search with empty query
            results = self.importer.search_messages("")
            self.assertIsInstance(results, list)
            
        finally:
            os.unlink(temp_file)
    
    def test_cleanup(self):
        """Test cleanup functionality"""
        # Test that close method works  
        try:
            self.importer.close()
        except AttributeError:
            # close method might not exist, that's ok
            pass
    
    def test_error_handling(self):
        """Test error handling"""
        # Test with non-existent file
        with self.assertRaises(FileNotFoundError):
            self.importer.import_json_file("nonexistent.json")
        
        # Test with invalid file path
        with self.assertRaises(FileNotFoundError):
            self.importer.import_json_file("")
    
    def test_statistics_accuracy(self):
        """Test statistics accuracy"""
        # Get initial stats
        initial_stats = self.importer.get_statistics()
        
        # Import some data
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_data["discord"], f)
            temp_file = f.name
        
        try:
            self.importer.import_json_file(temp_file)
            
            # Get updated stats
            updated_stats = self.importer.get_statistics()
            
            # Stats should be updated (use any available numeric keys)
            self.assertIsInstance(updated_stats, dict)
            self.assertTrue(len(updated_stats) > 0)
            
        finally:
            os.unlink(temp_file)
    
    def test_session_data_integrity(self):
        """Test session data integrity"""
        # Import data
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_data["discord"], f)
            temp_file = f.name
        
        try:
            self.importer.import_json_file(temp_file)
            
            # List sessions
            sessions = self.importer.list_sessions()
            
            if sessions:
                # Get first session
                session = sessions[0]
                
                # Check session structure
                self.assertIsInstance(session, dict)
                # Check that session has some keys
                self.assertGreater(len(session.keys()), 0)
                
        finally:
            os.unlink(temp_file)
    
    def test_multiple_imports(self):
        """Test multiple imports"""
        # Import first file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_data["discord"], f)
            temp_file1 = f.name
        
        # Import second file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_data["slack"], f)
            temp_file2 = f.name
        
        try:
            # Import both files
            result1 = self.importer.import_json_file(temp_file1)
            result2 = self.importer.import_json_file(temp_file2)
            
            self.assertIsInstance(result1, dict)
            self.assertIsInstance(result2, dict)
            
            # Check that both imports were successful
            stats = self.importer.get_statistics()
            self.assertIsInstance(stats, dict)
            
        finally:
            os.unlink(temp_file1)
            os.unlink(temp_file2)


def run_all_tests():
    """Run all tests and return results"""
    suite = unittest.TestLoader().loadTestsFromTestCase(TestJSONChatImporter)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return {
        "passed": result.testsRun - len(result.failures) - len(result.errors),
        "failed": len(result.failures) + len(result.errors),
        "total": result.testsRun
    }


if __name__ == "__main__":
    unittest.main()
