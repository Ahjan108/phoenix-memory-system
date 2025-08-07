#!/usr/bin/env python3
"""
IT-02 Module Tests
Phoenix Memory System - Test Generator Testing
"""

import unittest
import json
import time
from datetime import datetime
from module import Module
from it_02 import TestDataGenerator, TestRecord, generate_test_data


class TestTestDataGenerator(unittest.TestCase):
    """Test cases for Test Data Generator functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.generator = TestDataGenerator()
        self.test_data = generate_test_data()
    
    def test_01_record_creation(self):
        """Test test record creation and serialization"""
        record = TestRecord(
            id="test-123",
            timestamp=datetime.now(),
            data_type="test",
            content={"key": "value"},
            metadata={"version": "1.0"},
            tags=["test", "data"],
            priority=1,
            source="test"
        )
        
        self.assertEqual(record.data_type, "test")
        self.assertEqual(record.content["key"], "value")
        self.assertEqual(record.priority, 1)
    
    def test_02_record_serialization(self):
        """Test record serialization to/from dict"""
        original_record = TestRecord(
            id="test-456",
            timestamp=datetime.now(),
            data_type="serialization_test",
            content={"test": "data"},
            metadata={"version": "1.0"},
            tags=["test"],
            priority=2,
            source="test"
        )
        
        # Convert to dict
        record_dict = original_record.to_dict()
        self.assertIsInstance(record_dict, dict)
        self.assertEqual(record_dict["data_type"], "serialization_test")
        
        # Convert back from dict
        restored_record = TestRecord.from_dict(record_dict)
        self.assertEqual(restored_record.data_type, "serialization_test")
        self.assertEqual(restored_record.content["test"], "data")
    
    def test_03_user_data_generation(self):
        """Test user data generation"""
        records = self.generator.generate_test_data("user_data", 5)
        
        self.assertEqual(len(records), 5)
        for record in records:
            self.assertEqual(record.data_type, "user_data")
            self.assertIn("user_id", record.content)
            self.assertIn("name", record.content)
            self.assertIn("email", record.content)
    
    def test_04_memory_items_generation(self):
        """Test memory items generation"""
        records = self.generator.generate_test_data("memory_items", 3)
        
        self.assertEqual(len(records), 3)
        for record in records:
            self.assertEqual(record.data_type, "memory_item")
            self.assertIn("memory_type", record.content)
            self.assertIn("topic", record.content)
            self.assertIn("confidence", record.content)
    
    def test_05_rules_generation(self):
        """Test rules generation"""
        records = self.generator.generate_test_data("rules", 2)
        
        self.assertEqual(len(records), 2)
        for record in records:
            self.assertEqual(record.data_type, "rule")
            self.assertIn("rule_type", record.content)
            self.assertIn("domain", record.content)
            self.assertIn("conditions", record.content)
    
    def test_06_conflicts_generation(self):
        """Test conflicts generation"""
        records = self.generator.generate_test_data("conflicts", 2)
        
        self.assertEqual(len(records), 2)
        for record in records:
            self.assertEqual(record.data_type, "conflict")
            self.assertIn("conflict_type", record.content)
            self.assertIn("severity", record.content)
            self.assertIn("resolution_status", record.content)
    
    def test_07_patterns_generation(self):
        """Test patterns generation"""
        records = self.generator.generate_test_data("patterns", 3)
        
        self.assertEqual(len(records), 3)
        for record in records:
            self.assertEqual(record.data_type, "pattern")
            self.assertIn("pattern_type", record.content)
            self.assertIn("complexity", record.content)
            self.assertIn("confidence", record.content)
    
    def test_08_sessions_generation(self):
        """Test sessions generation"""
        records = self.generator.generate_test_data("sessions", 4)
        
        self.assertEqual(len(records), 4)
        for record in records:
            self.assertEqual(record.data_type, "session")
            self.assertIn("session_type", record.content)
            self.assertIn("duration_minutes", record.content)
            self.assertIn("effectiveness", record.content)
    
    def test_09_conversations_generation(self):
        """Test conversations generation"""
        records = self.generator.generate_test_data("conversations", 3)
        
        self.assertEqual(len(records), 3)
        for record in records:
            self.assertEqual(record.data_type, "conversation")
            self.assertIn("conversation_type", record.content)
            self.assertIn("participants_count", record.content)
            self.assertIn("messages", record.content)
    
    def test_10_code_snippets_generation(self):
        """Test code snippets generation"""
        records = self.generator.generate_test_data("code_snippets", 5)
        
        self.assertEqual(len(records), 5)
        for record in records:
            self.assertEqual(record.data_type, "code_snippet")
            self.assertIn("language", record.content)
            self.assertIn("complexity", record.content)
            self.assertIn("code", record.content)
    
    def test_11_documents_generation(self):
        """Test documents generation"""
        records = self.generator.generate_test_data("documents", 2)
        
        self.assertEqual(len(records), 2)
        for record in records:
            self.assertEqual(record.data_type, "document")
            self.assertIn("document_type", record.content)
            self.assertIn("format", record.content)
            self.assertIn("word_count", record.content)
    
    def test_12_analytics_generation(self):
        """Test analytics generation"""
        records = self.generator.generate_test_data("analytics", 3)
        
        self.assertEqual(len(records), 3)
        for record in records:
            self.assertEqual(record.data_type, "analytics")
            self.assertIn("metric_type", record.content)
            self.assertIn("time_period", record.content)
            self.assertIn("metrics", record.content)
    
    def test_13_bulk_data_generation(self):
        """Test bulk data generation"""
        specifications = {
            "user_data": 3,
            "memory_items": 2,
            "rules": 1,
            "conflicts": 1
        }
        
        results = self.generator.generate_bulk_data(specifications)
        
        self.assertIn("user_data", results)
        self.assertIn("memory_items", results)
        self.assertIn("rules", results)
        self.assertIn("conflicts", results)
        
        self.assertEqual(len(results["user_data"]), 3)
        self.assertEqual(len(results["memory_items"]), 2)
        self.assertEqual(len(results["rules"]), 1)
        self.assertEqual(len(results["conflicts"]), 1)
    
    def test_14_available_types(self):
        """Test available types retrieval"""
        types = self.generator.get_available_types()
        
        self.assertIsInstance(types, list)
        self.assertGreater(len(types), 0)
        self.assertIn("user_data", types)
        self.assertIn("memory_items", types)
        self.assertIn("rules", types)
    
    def test_15_generator_statistics(self):
        """Test generator statistics"""
        stats = self.generator.get_statistics()
        
        self.assertIn("available_types", stats)
        self.assertIn("types", stats)
        self.assertIn("config", stats)
        self.assertGreater(stats["available_types"], 0)
    
    def test_16_invalid_data_type(self):
        """Test error handling for invalid data type"""
        with self.assertRaises(ValueError):
            self.generator.generate_test_data("invalid_type", 1)
    
    def test_17_large_count_generation(self):
        """Test large count generation"""
        records = self.generator.generate_test_data("user_data", 100)
        
        self.assertEqual(len(records), 100)
        for record in records:
            self.assertEqual(record.data_type, "user_data")
    
    def test_18_data_quality(self):
        """Test data quality and realism"""
        records = self.generator.generate_test_data("user_data", 10)
        
        for record in records:
            # Check that user data is realistic
            self.assertIsInstance(record.content["age"], int)
            self.assertGreaterEqual(record.content["age"], 18)
            self.assertLessEqual(record.content["age"], 80)
            
            self.assertIn(record.content["occupation"], 
                         ['Developer', 'Designer', 'Manager', 'Analyst', 'Engineer', 'Consultant'])
    
    def test_19_timestamp_distribution(self):
        """Test timestamp distribution"""
        records = self.generator.generate_test_data("memory_items", 50)
        
        timestamps = [record.timestamp for record in records]
        # Check that timestamps are distributed over time
        time_diffs = [abs((timestamps[i] - timestamps[i-1]).total_seconds()) 
                     for i in range(1, len(timestamps))]
        
        # Should have some variation in timestamps
        self.assertGreater(len(set(time_diffs)), 1)
    
    def test_20_comprehensive_generation(self):
        """Test comprehensive data generation"""
        all_types = self.generator.get_available_types()
        total_records = 0
        
        for data_type in all_types:
            records = self.generator.generate_test_data(data_type, 2)
            total_records += len(records)
            
            for record in records:
                self.assertIn(record.data_type, ["user_data", "memory_item", "rule", "conflict", "pattern", "session", "conversation", "code_snippet", "document", "analytics"])
                self.assertIsInstance(record.content, dict)
                self.assertIsInstance(record.metadata, dict)
                self.assertIsInstance(record.tags, list)
        
        self.assertEqual(total_records, len(all_types) * 2)


class TestModuleInterface(unittest.TestCase):
    """Test cases for standard module interface"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.module = Module()
    
    def tearDown(self):
        """Clean up after tests"""
        if self.module:
            self.module.close()
    
    def test_01_module_initialization(self):
        """Test module initialization"""
        self.assertEqual(self.module.name, "IT-02")
        self.assertEqual(self.module.version, "1.0.0")
        self.assertEqual(self.module.status, "ready")
    
    def test_02_health_check(self):
        """Test health check"""
        health = self.module.health_check()
        
        self.assertEqual(health["module"], "IT-02")
        self.assertEqual(health["version"], "1.0.0")
        self.assertIn("status", health)
        self.assertIn("available_types", health)
    
    def test_03_get_available_types_operation(self):
        """Test get available types operation"""
        result = self.module.process({
            'operation': 'get_available_types',
            'params': {}
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['operation'], 'get_available_types')
        self.assertIsInstance(result['result'], list)
    
    def test_04_generate_test_data_operation(self):
        """Test generate test data operation"""
        result = self.module.process({
            'operation': 'generate_test_data',
            'params': {
                'data_type': 'user_data',
                'count': 3
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['operation'], 'generate_test_data')
        self.assertEqual(result['count'], 3)
        self.assertIsInstance(result['result'], list)
    
    def test_05_generate_bulk_data_operation(self):
        """Test generate bulk data operation"""
        result = self.module.process({
            'operation': 'generate_bulk_data',
            'params': {
                'specifications': {
                    'user_data': 2,
                    'memory_items': 2
                }
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['operation'], 'generate_bulk_data')
        self.assertIsInstance(result['result'], dict)
    
    def test_06_generate_10k_records_operation(self):
        """Test generate 10k records operation"""
        result = self.module.process({
            'operation': 'generate_10k_records',
            'params': {}
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['operation'], 'generate_10k_records')
        self.assertGreaterEqual(result['total_records'], 10000)
        self.assertIsInstance(result['result'], dict)
    
    def test_07_get_generator_stats_operation(self):
        """Test get generator stats operation"""
        result = self.module.process({
            'operation': 'get_generator_stats',
            'params': {}
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['operation'], 'get_generator_stats')
        self.assertIsInstance(result['result'], dict)
    
    def test_08_get_schema(self):
        """Test schema retrieval"""
        schema = self.module.get_schema()
        
        self.assertIn('input', schema)
        self.assertIn('output', schema)
        self.assertIn('properties', schema['input'])
        self.assertIn('properties', schema['output'])
    
    def test_09_module_test(self):
        """Test module self-test"""
        test_result = self.module.test()
        
        self.assertIn('passed', test_result)
        self.assertIn('failed', test_result)
        self.assertIn('total', test_result)
        self.assertIn('results', test_result)
        
        # Should have at least 10 tests
        self.assertGreaterEqual(test_result['total'], 10)
    
    def test_10_error_handling(self):
        """Test error handling for unknown operations"""
        result = self.module.process({
            'operation': 'unknown_operation',
            'params': {}
        })
        
        self.assertEqual(result['status'], 'error')
        self.assertIn('error', result)


if __name__ == '__main__':
    # Run tests
    unittest.main(verbosity=2)
