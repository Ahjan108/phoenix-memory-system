#!/usr/bin/env python3
"""Test suite for DF-05 Data Validator Module"""

import unittest
import tempfile
import json
import sqlite3
import os
from df_05 import DataValidator


class TestDataValidator(unittest.TestCase):
    """Test cases for DataValidator class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_db = tempfile.mktemp(suffix='.db')
        self.validator = DataValidator(self.temp_db)
        self._create_test_database()
    
    def tearDown(self):
        """Clean up test fixtures"""
        if os.path.exists(self.temp_db):
            os.unlink(self.temp_db)
    
    def _create_test_database(self):
        """Create test database with sample data"""
        conn = sqlite3.connect(self.temp_db)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE memory_items (
                id INTEGER PRIMARY KEY,
                content TEXT,
                timestamp TEXT,
                session_id TEXT,
                metadata TEXT
            )
        ''')
        
        cursor.execute('''
            INSERT INTO memory_items (content, timestamp, session_id, metadata)
            VALUES (?, ?, ?, ?)
        ''', ("Test content", "2023-01-01T10:00:00Z", "session_1", "{}"))
        
        conn.commit()
        conn.close()
    
    def test_initialization(self):
        """Test DataValidator initialization"""
        self.assertIsNotNone(self.validator)
        self.assertEqual(self.validator.db_path, self.temp_db)
    
    def test_validate_database(self):
        """Test validating entire database"""
        result = self.validator.validate_database()
        self.assertIsInstance(result, dict)
        self.assertIn("total_items", result)
    
    def test_validate_table(self):
        """Test validating a specific table"""
        result = self.validator.validate_table("memory_items")
        self.assertIsInstance(result, dict)
    
    def test_batch_validation(self):
        """Test batch validation"""
        items = [{"content": "Test", "timestamp": "2023-01-01T10:00:00Z"}]
        results = self.validator.batch_validate(items, "memory_items")
        self.assertIsInstance(results, list)
    
    def test_validation_statistics(self):
        """Test getting validation statistics"""
        self.validator.validate_database()
        stats = self.validator.get_validation_statistics()
        self.assertIsInstance(stats, dict)
    
    def test_generate_report(self):
        """Test generating validation report"""
        result = self.validator.validate_database()
        report = self.validator.generate_validation_report(result)
        self.assertIsInstance(report, str)
    
    def test_schema_validation(self):
        """Test schema validation"""
        schema = {"required_fields": ["content"], "field_types": {"content": str}}
        result = self.validator.validate_schema("test_table", schema)
        self.assertTrue(result["is_valid"])
    
    def test_integrity_checks(self):
        """Test data integrity checks"""
        result = self.validator.run_integrity_checks()
        self.assertIsInstance(result, dict)
    
    def test_custom_rules(self):
        """Test custom validation rules"""
        rules = {"memory_items": {"content_min_length": 5}}
        self.validator.add_custom_validation_rules(rules)
        self.assertIsNotNone(self.validator.custom_rules)
    
    def test_auto_fix(self):
        """Test auto-fix functionality"""
        item = {"content": "  test  ", "timestamp": "2023-01-01 10:00:00"}
        fixed = self.validator.fix_common_issues(item, "memory_items")
        self.assertEqual(fixed["content"], "test")


def run_all_tests():
    """Run all tests and return results"""
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestDataValidator)
    runner = unittest.TextTestRunner(verbosity=0)
    result = runner.run(suite)
    
    return {
        "passed": result.testsRun - len(result.failures) - len(result.errors),
        "failed": len(result.failures) + len(result.errors),
        "total": result.testsRun
    }


if __name__ == "__main__":
    unittest.main()