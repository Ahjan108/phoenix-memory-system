#!/usr/bin/env python3
"""
AI-02: Pattern Recognizer Tests
Phoenix Memory System - Test suite for pattern recognition functionality
"""

import unittest
import tempfile
import os
from datetime import datetime
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))

from ai_02 import PatternRecognizer, generate_test_data
from module import Module


class TestPatternRecognizer(unittest.TestCase):
    """Test cases for PatternRecognizer class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.recognizer = PatternRecognizer(db_path=self.temp_db.name)
    
    def tearDown(self):
        """Clean up test fixtures"""
        self.recognizer.close()
        os.unlink(self.temp_db.name)
    
    def test_initialization(self):
        """Test recognizer initialization"""
        self.assertIsNotNone(self.recognizer)
        self.assertIsNotNone(self.recognizer.connection)
    
    def test_sequential_pattern_mining(self):
        """Test sequential pattern mining"""
        sequences = [
            ["A", "B", "C"],
            ["A", "B", "D"],
            ["A", "C", "D"],
            ["B", "C", "D"]
        ]
        
        patterns = self.recognizer.mine_sequential_patterns(sequences, min_support=0.5)
        
        self.assertIsInstance(patterns, list)
        self.assertGreater(len(patterns), 0)
        
        # Check pattern structure
        for pattern in patterns:
            self.assertIn('pattern', pattern)
            self.assertIn('support', pattern)
            self.assertIn('confidence', pattern)
            self.assertIn('frequency', pattern)
    
    def test_frequency_analysis(self):
        """Test frequency pattern analysis"""
        data = [
            "hello world test",
            "hello python programming",
            "world programming test",
            "hello test"
        ]
        
        analysis = self.recognizer.analyze_frequency_patterns(data)
        
        self.assertIn('word_frequency', analysis)
        self.assertIn('character_patterns', analysis)
        self.assertIn('length_distribution', analysis)
        self.assertGreater(analysis['total_items'], 0)
    
    def test_temporal_pattern_detection(self):
        """Test temporal pattern detection"""
        timestamped_data = [
            (datetime(2024, 1, 15, 10, 0), "event1"),
            (datetime(2024, 1, 15, 10, 5), "event2"),
            (datetime(2024, 1, 15, 10, 10), "event3"),
            (datetime(2024, 1, 15, 11, 0), "event4")
        ]
        
        patterns = self.recognizer.detect_temporal_patterns(timestamped_data)
        
        self.assertIn('hourly_distribution', patterns)
        self.assertIn('average_interval', patterns)
        self.assertIn('total_events', patterns)
        self.assertEqual(patterns['total_events'], 4)
    
    def test_pattern_storage_retrieval(self):
        """Test pattern storage and retrieval"""
        # Mine some patterns first
        sequences = [["A", "B"], ["A", "B"], ["A", "C"]]
        patterns = self.recognizer.mine_sequential_patterns(sequences, min_support=0.3)
        
        # Retrieve patterns
        stored_patterns = self.recognizer.get_patterns()
        
        self.assertIsInstance(stored_patterns, list)
        self.assertGreater(len(stored_patterns), 0)
    
    def test_statistics(self):
        """Test statistics generation"""
        # Generate some patterns first
        sequences = [["A", "B"], ["B", "C"], ["A", "B", "C"]]
        self.recognizer.mine_sequential_patterns(sequences)
        
        stats = self.recognizer.get_statistics()
        
        self.assertIn('total_patterns', stats)
        self.assertIn('pattern_types', stats)
        self.assertIsInstance(stats['total_patterns'], int)


class TestModule(unittest.TestCase):
    """Test cases for Module class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.module = Module()
    
    def tearDown(self):
        """Clean up test fixtures"""
        self.module.close()
    
    def test_initialization(self):
        """Test module initialization"""
        self.assertEqual(self.module.name, "AI-02")
        self.assertEqual(self.module.version, "1.0.0")
        self.assertTrue(self.module.initialized)
    
    def test_health_check(self):
        """Test health check"""
        health = self.module.health_check()
        self.assertEqual(health["status"], "healthy")
        self.assertEqual(health["module"], "AI-02")
    
    def test_mine_patterns_operation(self):
        """Test mine_patterns operation"""
        result = self.module.process({
            "operation": "mine_patterns",
            "params": {
                "sequences": [["A", "B", "C"], ["A", "B", "D"], ["A", "C"]],
                "min_support": 0.5
            }
        })
        
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["operation"], "mine_patterns")
        self.assertIn("patterns", result["result"])
    
    def test_analyze_frequency_operation(self):
        """Test analyze_frequency operation"""
        result = self.module.process({
            "operation": "analyze_frequency",
            "params": {
                "data": ["hello world", "hello test", "world test"]
            }
        })
        
        self.assertEqual(result["status"], "success")
        self.assertIn("word_frequency", result["result"])
    
    def test_detect_temporal_operation(self):
        """Test detect_temporal operation"""
        result = self.module.process({
            "operation": "detect_temporal",
            "params": {
                "timestamped_data": [
                    ("2024-01-15T10:00:00", "event1"),
                    ("2024-01-15T10:05:00", "event2")
                ]
            }
        })
        
        self.assertEqual(result["status"], "success")
        self.assertIn("hourly_distribution", result["result"])
    
    def test_get_patterns_operation(self):
        """Test get_patterns operation"""
        # First create some patterns
        self.module.process({
            "operation": "mine_patterns",
            "params": {"sequences": [["A", "B"], ["A", "B"]]}
        })
        
        result = self.module.process({
            "operation": "get_patterns",
            "params": {"min_confidence": 0.0}
        })
        
        self.assertEqual(result["status"], "success")
        self.assertIn("patterns", result["result"])
    
    def test_get_statistics_operation(self):
        """Test get_statistics operation"""
        result = self.module.process({
            "operation": "get_statistics"
        })
        
        self.assertEqual(result["status"], "success")
        self.assertIn("total_patterns", result["result"])
    
    def test_invalid_operation(self):
        """Test invalid operation handling"""
        result = self.module.process({
            "operation": "invalid_operation"
        })
        
        self.assertEqual(result["status"], "error")
        self.assertIn("Unknown operation", result["message"])
    
    def test_missing_parameters(self):
        """Test missing parameters handling"""
        result = self.module.process({
            "operation": "mine_patterns",
            "params": {}
        })
        
        self.assertEqual(result["status"], "error")
        self.assertIn("sequences parameter is required", result["message"])
    
    def test_schema(self):
        """Test schema retrieval"""
        schema = self.module.get_schema()
        self.assertIn("input", schema)
        self.assertIn("output", schema)
        self.assertIn("operation", schema["input"]["properties"])
    
    def test_config_loading(self):
        """Test configuration loading"""
        config = self.module.get_default_config()
        self.assertIn("db_path", config)
        self.assertIn("min_support", config)
        self.assertIn("min_confidence", config)


def run_all_tests():
    """Run all tests and return results"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestPatternRecognizer))
    suite.addTests(loader.loadTestsFromTestCase(TestModule))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Return results
    return {
        "passed": result.testsRun - len(result.failures) - len(result.errors),
        "failed": len(result.failures) + len(result.errors),
        "total": result.testsRun
    }


if __name__ == "__main__":
    # Run tests
    results = run_all_tests()
    print(f"\nTest Results: {results['passed']} passed, {results['failed']} failed out of {results['total']} total")
    
    # Exit with error code if any tests failed
    exit(1 if results['failed'] > 0 else 0)