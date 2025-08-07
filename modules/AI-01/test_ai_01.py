#!/usr/bin/env python3
"""
AI-01 Test Suite
Phoenix Memory System - Conflict Detector Tests
"""

import unittest
import json
import tempfile
import os
from datetime import datetime

# Import the module components
from ai_01 import ConflictDetector
from module import Module


class TestConflictDetector(unittest.TestCase):
    """Test the core ConflictDetector class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.detector = ConflictDetector(config={
            'similarity_threshold': 0.8,
            'contradiction_threshold': 0.7
        })
    
    def test_initialization(self):
        """Test detector initialization"""
        self.assertIsNotNone(self.detector)
        self.assertEqual(self.detector.config.get('similarity_threshold'), 0.8)
        self.assertEqual(self.detector.config.get('contradiction_threshold'), 0.7)
        self.assertIsInstance(self.detector.contradiction_patterns, list)
    
    def test_preprocess_text(self):
        """Test text preprocessing"""
        test_cases = [
            ("Hello World!", "hello world"),
            ("  Multiple   Spaces  ", "multiple spaces"),
            ("UPPER CASE", "upper case"),
            ("Mixed-Case_Text", "mixed case text"),
            ("", ""),
        ]
        
        for input_text, expected in test_cases:
            result = self.detector.preprocess_text(input_text)
            self.assertEqual(result, expected)
    
    def test_calculate_semantic_similarity(self):
        """Test semantic similarity calculation"""
        # Identical texts
        similarity = self.detector.calculate_semantic_similarity("hello world", "hello world")
        self.assertEqual(similarity, 1.0)
        
        # Similar texts
        similarity = self.detector.calculate_semantic_similarity("hello world", "hello earth")
        self.assertGreater(similarity, 0.0)
        self.assertLess(similarity, 1.0)
        
        # Different texts
        similarity = self.detector.calculate_semantic_similarity("hello world", "goodbye universe")
        self.assertLess(similarity, 0.5)
    
    def test_extract_entities(self):
        """Test entity extraction"""
        text = "John Smith works at Microsoft"
        entities = self.detector.extract_entities(text)
        self.assertIsInstance(entities, list)
    
    def test_detect_logical_contradictions(self):
        """Test logical contradiction detection"""
        contradictions = self.detector.detect_logical_contradictions("must do this", "must not do this")
        self.assertIsInstance(contradictions, list)
    
    def test_detect_semantic_opposites(self):
        """Test semantic opposite detection"""
        opposites = self.detector.detect_semantic_opposites("increase speed", "decrease speed")
        self.assertIsInstance(opposites, list)
    
    def test_detect_conflicts(self):
        """Test conflict detection in rule lists"""
        rules = [
            {'id': '1', 'text': 'Users must be 18 or older', 'category': 'age'},
            {'id': '2', 'text': 'Users must be 21 or older', 'category': 'age'},
            {'id': '3', 'text': 'Allow access to all users', 'category': 'access'},
            {'id': '4', 'text': 'Deny access to users', 'category': 'access'}
        ]
        
        conflicts = self.detector.detect_conflicts(rules)
        self.assertIsInstance(conflicts, list)
    
    def test_analyze_rule_set(self):
        """Test rule set analysis"""
        rules = [
            {'id': '1', 'text': 'Users must be 18 or older', 'category': 'age'},
            {'id': '2', 'text': 'Users must be 21 or older', 'category': 'age'}
        ]
        
        analysis = self.detector.analyze_rule_set(rules)
        self.assertIsInstance(analysis, dict)
        self.assertIn('total_rules', analysis)
        self.assertIn('total_conflicts', analysis)
    
    def test_get_health_status(self):
        """Test health status"""
        status = self.detector.get_health_status()
        self.assertIsInstance(status, dict)
        self.assertIn('status', status)


class TestModule(unittest.TestCase):
    """Test the Module interface"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.module = Module()
    
    def test_initialization(self):
        """Test module initialization"""
        self.assertEqual(self.module.name, "AI-01")
        self.assertEqual(self.module.version, "1.0.0")
        self.assertIn(self.module.status, ["initialized", "ready", "error"])
        self.assertIsNotNone(self.module.detector)
    
    def test_health_check(self):
        """Test health check functionality"""
        health = self.module.health_check()
        self.assertIsInstance(health, dict)
        self.assertIn('status', health)
        self.assertIn('module', health)
        self.assertIn('version', health)
        
        self.assertEqual(health['module'], "AI-01")
        self.assertEqual(health['version'], "1.0.0")
    
    def test_process_detect_conflicts(self):
        """Test conflict detection operation"""
        result = self.module.process({
            "operation": "detect_conflicts",
            "params": {
                "rules": [
                    {'id': '1', 'text': 'Allow access'},
                    {'id': '2', 'text': 'Deny access'}
                ]
            }
        })
        
        self.assertIsInstance(result, dict)
        self.assertIn('status', result)
        self.assertIn('operation', result)
    
    def test_process_calculate_similarity(self):
        """Test similarity calculation operation"""
        result = self.module.process({
            "operation": "calculate_similarity",
            "params": {
                "text1": "Allow access",
                "text2": "Permit access"
            }
        })
        
        self.assertIsInstance(result, dict)
        self.assertIn('status', result)
        self.assertIn('operation', result)
    
    def test_process_extract_entities(self):
        """Test entity extraction operation"""
        result = self.module.process({
            "operation": "extract_entities",
            "params": {
                "text": "John Smith works at Microsoft"
            }
        })
        
        self.assertIsInstance(result, dict)
        self.assertIn('status', result)
        self.assertIn('operation', result)
    
    def test_process_preprocess_text(self):
        """Test text preprocessing operation"""
        result = self.module.process({
            "operation": "preprocess_text",
            "params": {
                "text": "Hello World! This is a test."
            }
        })
        
        self.assertIsInstance(result, dict)
        self.assertIn('status', result)
        self.assertIn('operation', result)
    
    def test_process_analyze_rule_set(self):
        """Test rule set analysis operation"""
        result = self.module.process({
            "operation": "analyze_rule_set",
            "params": {
                "rules": [
                    {'id': '1', 'text': 'Rule A'},
                    {'id': '2', 'text': 'Rule B'}
                ]
            }
        })
        
        self.assertIsInstance(result, dict)
        self.assertIn('status', result)
        self.assertIn('operation', result)
    
    def test_process_invalid_operation(self):
        """Test invalid operation handling"""
        result = self.module.process({
            "operation": "invalid_operation",
            "params": {}
        })
        
        self.assertIsInstance(result, dict)
        self.assertEqual(result['status'], 'error')
        self.assertIn('error', result)
    
    def test_get_schema(self):
        """Test schema generation"""
        schema = self.module.get_schema()
        self.assertIsInstance(schema, dict)
        self.assertIn('input', schema)
        self.assertIn('output', schema)
        
        # Check input schema
        input_schema = schema['input']
        self.assertIn('type', input_schema)
        self.assertIn('properties', input_schema)
        
        # Check output schema
        output_schema = schema['output']
        self.assertIn('type', output_schema)
        self.assertIn('properties', output_schema)
    
    def test_test_method(self):
        """Test the test method"""
        result = self.module.test()
        self.assertIsInstance(result, dict)
        self.assertIn('passed', result)
        self.assertIn('failed', result)
        
        self.assertGreaterEqual(result['passed'], 0)
        self.assertGreaterEqual(result['failed'], 0)
    
    def test_config_loading(self):
        """Test configuration loading"""
        # Create temporary config file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            config = {
                "similarity_threshold": 0.9,
                "contradiction_threshold": 0.8
            }
            json.dump(config, f)
            config_path = f.name
        
        try:
            module = Module(config_path)
            self.assertEqual(module.config.get('similarity_threshold'), 0.9)
            self.assertEqual(module.config.get('contradiction_threshold'), 0.8)
        finally:
            os.unlink(config_path)
    
    def test_context_manager(self):
        """Test context manager functionality"""
        with self.module as module:
            self.assertIs(module, self.module)
            self.assertEqual(module.status, "ready")
        
        # Module should be closed after context exit
        self.assertEqual(self.module.status, "closed")
    
    def test_error_handling(self):
        """Test error handling in processing"""
        # Test with invalid input
        result = self.module.process({
            "operation": "detect_conflicts",
            "params": {
                "rules": None  # Invalid input
            }
        })
        
        self.assertIsInstance(result, dict)
        # Should handle gracefully or return error status


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete module"""
    
    def test_complete_workflow(self):
        """Test complete workflow from initialization to conflict detection"""
        # Initialize module
        module = Module()
        
        # Check health
        health = module.health_check()
        self.assertIn(health['status'], ['healthy', 'unhealthy'])
        
        # Detect conflicts
        rules = [
            {'id': '1', 'text': 'Users must be 18 or older', 'category': 'age'},
            {'id': '2', 'text': 'Users must be 21 or older', 'category': 'age'},
            {'id': '3', 'text': 'Allow access to all users', 'category': 'access'},
            {'id': '4', 'text': 'Deny access to users', 'category': 'access'}
        ]
        
        result = module.process({
            "operation": "detect_conflicts",
            "params": {"rules": rules}
        })
        
        self.assertIsInstance(result, dict)
        self.assertIn('status', result)
        
        # Close module
        module.close()
        self.assertEqual(module.status, 'closed')
    
    def test_performance_with_large_rule_set(self):
        """Test performance with larger rule sets"""
        # Generate test rules
        rules = []
        for i in range(50):
            if i % 2 == 0:
                rules.append({'id': f'rule_{i}', 'text': f'Allow access for user {i}', 'category': 'access'})
            else:
                rules.append({'id': f'rule_{i}', 'text': f'Deny access for user {i}', 'category': 'access'})
        
        module = Module()
        
        # Time the operation
        import time
        start_time = time.time()
        
        result = module.process({
            "operation": "detect_conflicts",
            "params": {"rules": rules}
        })
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Should complete within reasonable time (less than 10 seconds)
        self.assertLess(duration, 10.0)
        self.assertIsInstance(result, dict)
        
        module.close()


if __name__ == '__main__':
    # Run all tests
    unittest.main(verbosity=2) 