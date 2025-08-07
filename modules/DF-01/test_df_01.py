#!/usr/bin/env python3
"""
Test Suite for DF-01 Core Database Schema Module
Phoenix Memory System - Data Foundation Layer
"""

import unittest
import tempfile
import os
import json
import time
from datetime import datetime
from module import Module
from df_01 import DatabaseSchema, generate_test_data


class TestDatabaseSchema(unittest.TestCase):
    """Test cases for DatabaseSchema class"""
    
    def setUp(self):
        """Set up test database"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_phoenix_memory.db")
        self.db_schema = DatabaseSchema(db_path=self.db_path)
    
    def tearDown(self):
        """Clean up test database"""
        if self.db_schema:
            self.db_schema.close()
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        if os.path.exists(self.temp_dir):
            os.rmdir(self.temp_dir)
    
    def test_database_initialization(self):
        """Test database initialization"""
        self.assertIsNotNone(self.db_schema.connection)
        self.assertIsNotNone(self.db_schema.cursor)
        
        # Check if tables were created
        tables = ['memory_items', 'rules', 'conflicts', 'patterns', 'sessions']
        for table in tables:
            self.db_schema.cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'")
            result = self.db_schema.cursor.fetchone()
            self.assertIsNotNone(result, f"Table {table} was not created")
    
    def test_create_memory_item(self):
        """Test creating memory items"""
        # Test basic creation
        item_id = self.db_schema.create_memory_item(
            content="Test memory item",
            item_type="fact",
            source="test",
            tags="test,important",
            confidence=0.9
        )
        self.assertIsInstance(item_id, int)
        self.assertGreater(item_id, 0)
        
        # Test with metadata
        metadata = {"source": "test", "confidence": 0.95}
        item_id2 = self.db_schema.create_memory_item(
            content="Test memory item with metadata",
            item_type="rule",
            metadata=metadata
        )
        self.assertIsInstance(item_id2, int)
    
    def test_get_memory_item(self):
        """Test retrieving memory items"""
        # Create a test item
        item_id = self.db_schema.create_memory_item(
            content="Test memory item for retrieval",
            item_type="fact"
        )
        
        # Retrieve the item
        item = self.db_schema.get_memory_item(item_id)
        self.assertIsNotNone(item)
        self.assertEqual(item['content'], "Test memory item for retrieval")
        self.assertEqual(item['type'], "fact")
        
        # Test non-existent item
        non_existent = self.db_schema.get_memory_item(99999)
        self.assertIsNone(non_existent)
    
    def test_update_memory_item(self):
        """Test updating memory items"""
        # Create a test item
        item_id = self.db_schema.create_memory_item(
            content="Original content",
            item_type="fact"
        )
        
        # Update the item
        success = self.db_schema.update_memory_item(
            item_id,
            content="Updated content",
            tags="updated,important"
        )
        self.assertTrue(success)
        
        # Verify the update
        updated_item = self.db_schema.get_memory_item(item_id)
        self.assertEqual(updated_item['content'], "Updated content")
        self.assertEqual(updated_item['tags'], "updated,important")
    
    def test_delete_memory_item(self):
        """Test deleting memory items"""
        # Create a test item
        item_id = self.db_schema.create_memory_item(
            content="Item to delete",
            item_type="fact"
        )
        
        # Verify it exists
        item = self.db_schema.get_memory_item(item_id)
        self.assertIsNotNone(item)
        
        # Delete the item
        success = self.db_schema.delete_memory_item(item_id)
        self.assertTrue(success)
        
        # Verify it's deleted
        deleted_item = self.db_schema.get_memory_item(item_id)
        self.assertIsNone(deleted_item)
    
    def test_search_memory_items(self):
        """Test searching memory items"""
        # Create test items
        self.db_schema.create_memory_item("Python programming tips", "fact", tags="python,programming")
        self.db_schema.create_memory_item("Machine learning basics", "fact", tags="ml,ai")
        self.db_schema.create_memory_item("Database design principles", "rule", tags="database,design")
        
        # Test search by content
        results = self.db_schema.search_memory_items(query="Python")
        self.assertGreater(len(results), 0)
        self.assertIn("Python", results[0]['content'])
        
        # Test search by type
        results = self.db_schema.search_memory_items(item_type="fact")
        self.assertGreater(len(results), 0)
        for result in results:
            self.assertEqual(result['type'], "fact")
        
        # Test search by tags
        results = self.db_schema.search_memory_items(tags="programming")
        self.assertGreater(len(results), 0)
        self.assertIn("programming", results[0]['tags'])
    
    def test_create_rule(self):
        """Test creating rules"""
        rule_id = self.db_schema.create_rule(
            rule_text="Always test your code before deploying",
            category="coding",
            priority=3
        )
        self.assertIsInstance(rule_id, int)
        self.assertGreater(rule_id, 0)
    
    def test_get_rules(self):
        """Test retrieving rules"""
        # Create test rules
        self.db_schema.create_rule("Rule 1", "coding", 1)
        self.db_schema.create_rule("Rule 2", "writing", 2)
        self.db_schema.create_rule("Rule 3", "coding", 3)
        
        # Get all rules
        rules = self.db_schema.get_rules()
        self.assertGreater(len(rules), 0)
        
        # Get rules by category
        coding_rules = self.db_schema.get_rules(category="coding")
        self.assertGreater(len(coding_rules), 0)
        for rule in coding_rules:
            self.assertEqual(rule['category'], "coding")
    
    def test_session_management(self):
        """Test session creation and management"""
        # Create session
        success = self.db_schema.create_session("test_session_001")
        self.assertTrue(success)
        
        # End session
        success = self.db_schema.end_session("test_session_001", "Test session completed")
        self.assertTrue(success)
    
    def test_transaction_management(self):
        """Test transaction management"""
        # Begin transaction
        self.db_schema.begin_transaction()
        
        # Create items in transaction
        item1_id = self.db_schema.create_memory_item("Transaction item 1", "fact")
        item2_id = self.db_schema.create_memory_item("Transaction item 2", "fact")
        
        # Commit transaction
        self.db_schema.commit_transaction()
        
        # Verify items exist
        item1 = self.db_schema.get_memory_item(item1_id)
        item2 = self.db_schema.get_memory_item(item2_id)
        self.assertIsNotNone(item1)
        self.assertIsNotNone(item2)
    
    def test_transaction_rollback(self):
        """Test transaction rollback"""
        # Begin transaction
        self.db_schema.begin_transaction()
        
        # Create item in transaction
        item_id = self.db_schema.create_memory_item("Rollback item", "fact")
        
        # Rollback transaction
        self.db_schema.rollback_transaction()
        
        # Verify item doesn't exist
        item = self.db_schema.get_memory_item(item_id)
        self.assertIsNone(item)
    
    def test_database_stats(self):
        """Test database statistics"""
        # Create some test data
        self.db_schema.create_memory_item("Test item 1", "fact")
        self.db_schema.create_memory_item("Test item 2", "rule")
        self.db_schema.create_rule("Test rule", "coding")
        
        # Get stats
        stats = self.db_schema.get_database_stats()
        self.assertIsInstance(stats, dict)
        self.assertIn('memory_items_count', stats)
        self.assertIn('rules_count', stats)
        self.assertGreaterEqual(stats['memory_items_count'], 2)
        self.assertGreaterEqual(stats['rules_count'], 1)
    
    def test_migration_system(self):
        """Test migration system"""
        # Create a test migration
        migration_sql = """
        CREATE TABLE IF NOT EXISTS test_migration_table (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        
        success = self.db_schema.run_migration(migration_sql)
        self.assertTrue(success)
        
        # Verify table was created
        self.db_schema.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='test_migration_table'")
        result = self.db_schema.cursor.fetchone()
        self.assertIsNotNone(result)
    
    def test_performance_with_large_dataset(self):
        """Test performance with large dataset"""
        # Generate test data
        generate_test_data(self.db_schema, 1000)
        
        # Test search performance
        start_time = time.time()
        results = self.db_schema.search_memory_items(limit=100)
        end_time = time.time()
        
        # Should complete within reasonable time (less than 1 second)
        self.assertLess(end_time - start_time, 1.0)
        self.assertEqual(len(results), 100)
    
    def test_error_handling(self):
        """Test error handling"""
        # Test invalid memory item creation
        with self.assertRaises(Exception):
            self.db_schema.create_memory_item(None, "fact")
        
        # Test invalid rule creation
        with self.assertRaises(Exception):
            self.db_schema.create_rule(None, "coding")
        
        # Test invalid session creation
        with self.assertRaises(Exception):
            self.db_schema.create_session(None)


class TestModule(unittest.TestCase):
    """Test cases for Module class"""
    
    def setUp(self):
        """Set up test module"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_module.db")
        self.module = Module()
    
    def tearDown(self):
        """Clean up test module"""
        if self.module:
            self.module.close()
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        if os.path.exists(self.temp_dir):
            os.rmdir(self.temp_dir)
    
    def test_module_initialization(self):
        """Test module initialization"""
        self.assertEqual(self.module.name, "DF-01")
        self.assertEqual(self.module.version, "1.0.0")
        self.assertEqual(self.module.status, "ready")
    
    def test_health_check(self):
        """Test health check"""
        health = self.module.health_check()
        self.assertEqual(health['status'], 'healthy')
        self.assertEqual(health['module'], 'DF-01')
        self.assertEqual(health['version'], '1.0.0')
        self.assertIn('database_stats', health)
    
    def test_process_operations(self):
        """Test process operations"""
        # Test create memory item
        result = self.module.process({
            'operation': 'create_memory_item',
            'params': {
                'content': 'Test memory item',
                'item_type': 'fact',
                'source': 'test'
            }
        })
        self.assertEqual(result['status'], 'success')
        self.assertIsInstance(result['result'], int)
        
        # Test get memory item
        result = self.module.process({
            'operation': 'get_memory_item',
            'params': {'item_id': 1}
        })
        self.assertEqual(result['status'], 'success')
        self.assertIsNotNone(result['result'])
        
        # Test search memory items
        result = self.module.process({
            'operation': 'search_memory_items',
            'params': {'limit': 10}
        })
        self.assertEqual(result['status'], 'success')
        self.assertIsInstance(result['result'], list)
        
        # Test create rule
        result = self.module.process({
            'operation': 'create_rule',
            'params': {
                'rule_text': 'Test rule',
                'category': 'test',
                'priority': 1
            }
        })
        self.assertEqual(result['status'], 'success')
        
        # Test get rules
        result = self.module.process({
            'operation': 'get_rules',
            'params': {'active_only': True}
        })
        self.assertEqual(result['status'], 'success')
        self.assertIsInstance(result['result'], list)
        
        # Test create session
        result = self.module.process({
            'operation': 'create_session',
            'params': {'session_id': 'test_session'}
        })
        self.assertEqual(result['status'], 'success')
        
        # Test get stats
        result = self.module.process({
            'operation': 'get_stats'
        })
        self.assertEqual(result['status'], 'success')
        self.assertIsInstance(result['result'], dict)
    
    def test_invalid_operation(self):
        """Test invalid operation handling"""
        result = self.module.process({
            'operation': 'invalid_operation',
            'params': {}
        })
        self.assertEqual(result['status'], 'error')
        self.assertIn('error', result)
        self.assertIn('available_operations', result)
    
    def test_get_schema(self):
        """Test schema definition"""
        schema = self.module.get_schema()
        self.assertIn('input', schema)
        self.assertIn('output', schema)
        self.assertIn('operation', schema['input']['properties'])
        self.assertIn('params', schema['input']['properties'])
    
    def test_module_tests(self):
        """Test module self-tests"""
        test_results = self.module.test()
        self.assertIn('passed', test_results)
        self.assertIn('failed', test_results)
        self.assertIn('total', test_results)
        self.assertIn('results', test_results)
        
        # Should have at least 8 tests
        self.assertGreaterEqual(test_results['total'], 8)
        
        # All tests should pass
        self.assertEqual(test_results['failed'], 0)
        self.assertGreater(test_results['passed'], 0)


class TestIntegration(unittest.TestCase):
    """Integration tests"""
    
    def setUp(self):
        """Set up integration test"""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "integration_test.db")
        self.module = Module()
    
    def tearDown(self):
        """Clean up integration test"""
        if self.module:
            self.module.close()
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        if os.path.exists(self.temp_dir):
            os.rmdir(self.temp_dir)
    
    def test_full_workflow(self):
        """Test complete workflow"""
        # 1. Generate test data
        result = self.module.process({
            'operation': 'generate_test_data',
            'params': {'num_records': 100}
        })
        self.assertEqual(result['status'], 'success')
        
        # 2. Search for items
        result = self.module.process({
            'operation': 'search_memory_items',
            'params': {'limit': 50}
        })
        self.assertEqual(result['status'], 'success')
        self.assertGreater(len(result['result']), 0)
        
        # 3. Get database stats
        result = self.module.process({
            'operation': 'get_stats'
        })
        self.assertEqual(result['status'], 'success')
        self.assertGreater(result['result']['memory_items_count'], 0)
    
    def test_concurrent_operations(self):
        """Test concurrent operations"""
        # Create multiple items quickly
        for i in range(10):
            result = self.module.process({
                'operation': 'create_memory_item',
                'params': {
                    'content': f'Concurrent item {i}',
                    'item_type': 'fact'
                }
            })
            self.assertEqual(result['status'], 'success')
        
        # Verify all items were created
        result = self.module.process({
            'operation': 'search_memory_items',
            'params': {'query': 'Concurrent', 'limit': 20}
        })
        self.assertEqual(result['status'], 'success')
        # Check that we found at least 10 items (might be more due to previous test runs)
        self.assertGreaterEqual(len(result['result']), 10)


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2) 