#!/usr/bin/env python3
"""
EN-01 Test Suite - Prompt Tracker
Phoenix Memory System - Engine Layer

Comprehensive test suite for the Prompt Tracker module.
"""

import unittest
import tempfile
import os
import json
import time
from datetime import datetime
from module import Module


class TestEN01Module(unittest.TestCase):
    """Test suite for EN-01 Prompt Tracker Module"""
    
    def setUp(self):
        """Set up test environment"""
        # Create temporary database file
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.temp_db.close()
        
        # Create module with temporary database
        self.module = Module()
        self.module.prompt_tracker.db_path = self.temp_db.name
        self.module.prompt_tracker._initialize_database()
    
    def tearDown(self):
        """Clean up test environment"""
        if hasattr(self, 'module'):
            self.module.close()
        if hasattr(self, 'temp_db'):
            os.unlink(self.temp_db.name)
    
    def test_01_module_initialization(self):
        """Test module initialization"""
        self.assertEqual(self.module.name, "EN-01")
        self.assertEqual(self.module.version, "1.0.0")
        self.assertIsNotNone(self.module.prompt_tracker)
    
    def test_02_health_check(self):
        """Test health check functionality"""
        health = self.module.health_check()
        self.assertEqual(health['status'], 'healthy')
        self.assertEqual(health['module'], 'EN-01')
        self.assertEqual(health['version'], '1.0.0')
        self.assertIn('prompt_stats', health)
    
    def test_03_create_prompt(self):
        """Test creating a prompt"""
        result = self.module.process({
            'operation': 'create_prompt',
            'params': {
                'prompt_text': 'Test prompt for unit testing',
                'prompt_type': 'test',
                'prompt_version': '1.0',
                'metadata': {'test': True},
                'tags': 'test,unit',
                'source': 'test_suite'
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIsNotNone(result['result'])
        self.assertIsInstance(result['result'], str)
        
        # Store prompt_id for later tests
        self.prompt_id = result['result']
    
    def test_04_get_prompt(self):
        """Test retrieving a prompt"""
        # First create a prompt
        create_result = self.module.process({
            'operation': 'create_prompt',
            'params': {
                'prompt_text': 'Test prompt for retrieval',
                'prompt_type': 'test',
                'prompt_version': '1.0'
            }
        })
        
        prompt_id = create_result['result']
        
        # Now retrieve it
        result = self.module.process({
            'operation': 'get_prompt',
            'params': {'prompt_id': prompt_id}
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIsNotNone(result['result'])
        self.assertEqual(result['result']['prompt_text'], 'Test prompt for retrieval')
        self.assertEqual(result['result']['prompt_type'], 'test')
    
    def test_05_update_prompt(self):
        """Test updating a prompt"""
        # First create a prompt
        create_result = self.module.process({
            'operation': 'create_prompt',
            'params': {
                'prompt_text': 'Original prompt text',
                'prompt_type': 'test',
                'prompt_version': '1.0'
            }
        })
        
        prompt_id = create_result['result']
        
        # Update the prompt
        result = self.module.process({
            'operation': 'update_prompt',
            'params': {
                'prompt_id': prompt_id,
                'prompt_text': 'Updated prompt text',
                'prompt_version': '2.0'
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertTrue(result['result'])
        
        # Verify the update
        get_result = self.module.process({
            'operation': 'get_prompt',
            'params': {'prompt_id': prompt_id}
        })
        
        self.assertEqual(get_result['result']['prompt_text'], 'Updated prompt text')
        self.assertEqual(get_result['result']['prompt_version'], '2.0')
    
    def test_06_record_outcome(self):
        """Test recording an outcome"""
        # First create a prompt
        create_result = self.module.process({
            'operation': 'create_prompt',
            'params': {
                'prompt_text': 'Test prompt for outcome',
                'prompt_type': 'test',
                'prompt_version': '1.0'
            }
        })
        
        prompt_id = create_result['result']
        
        # Record an outcome
        result = self.module.process({
            'operation': 'record_outcome',
            'params': {
                'prompt_id': prompt_id,
                'outcome_text': 'Test outcome response',
                'outcome_type': 'response',
                'success_score': 0.85,
                'quality_score': 0.78,
                'response_time': 2.5,
                'metadata': {'test': True},
                'feedback': 'Good response'
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIsNotNone(result['result'])
        self.assertIsInstance(result['result'], str)
    
    def test_07_get_outcomes(self):
        """Test retrieving outcomes"""
        # First create a prompt and record outcomes
        create_result = self.module.process({
            'operation': 'create_prompt',
            'params': {
                'prompt_text': 'Test prompt for outcomes',
                'prompt_type': 'test',
                'prompt_version': '1.0'
            }
        })
        
        prompt_id = create_result['result']
        
        # Record multiple outcomes
        for i in range(3):
            self.module.process({
                'operation': 'record_outcome',
                'params': {
                    'prompt_id': prompt_id,
                    'outcome_text': f'Outcome {i+1}',
                    'outcome_type': 'response',
                    'success_score': 0.8 + (i * 0.05),
                    'quality_score': 0.7 + (i * 0.05)
                }
            })
        
        # Get outcomes for the prompt
        result = self.module.process({
            'operation': 'get_outcomes',
            'params': {'prompt_id': prompt_id, 'limit': 10}
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIsInstance(result['result'], list)
        self.assertEqual(len(result['result']), 3)
        
        # Test getting all outcomes
        all_result = self.module.process({
            'operation': 'get_outcomes',
            'params': {'limit': 10}
        })
        
        self.assertEqual(all_result['status'], 'success')
        self.assertIsInstance(all_result['result'], list)
    
    def test_08_create_prompt_version(self):
        """Test creating prompt versions"""
        # First create a prompt
        create_result = self.module.process({
            'operation': 'create_prompt',
            'params': {
                'prompt_text': 'Original prompt',
                'prompt_type': 'test',
                'prompt_version': '1.0'
            }
        })
        
        prompt_id = create_result['result']
        
        # Create a new version
        result = self.module.process({
            'operation': 'create_prompt_version',
            'params': {
                'prompt_id': prompt_id,
                'prompt_text': 'Updated prompt version',
                'version_number': 2,
                'changes_description': 'Improved clarity',
                'created_by': 'test_user'
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertTrue(result['result'])
    
    def test_09_get_prompt_versions(self):
        """Test retrieving prompt versions"""
        # First create a prompt and versions
        create_result = self.module.process({
            'operation': 'create_prompt',
            'params': {
                'prompt_text': 'Original prompt',
                'prompt_type': 'test',
                'prompt_version': '1.0'
            }
        })
        
        prompt_id = create_result['result']
        
        # Create multiple versions
        for i in range(3):
            self.module.process({
                'operation': 'create_prompt_version',
                'params': {
                    'prompt_id': prompt_id,
                    'prompt_text': f'Version {i+2} prompt',
                    'version_number': i+2,
                    'changes_description': f'Version {i+2} changes',
                    'created_by': 'test_user'
                }
            })
        
        # Get all versions
        result = self.module.process({
            'operation': 'get_prompt_versions',
            'params': {'prompt_id': prompt_id}
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIsInstance(result['result'], list)
        self.assertEqual(len(result['result']), 3)
    
    def test_10_record_analytics(self):
        """Test recording analytics"""
        # First create a prompt
        create_result = self.module.process({
            'operation': 'create_prompt',
            'params': {
                'prompt_text': 'Test prompt for analytics',
                'prompt_type': 'test',
                'prompt_version': '1.0'
            }
        })
        
        prompt_id = create_result['result']
        
        # Record analytics
        result = self.module.process({
            'operation': 'record_analytics',
            'params': {
                'prompt_id': prompt_id,
                'metric_name': 'usage_count',
                'metric_value': 15.5,
                'metric_unit': 'count',
                'metadata': {'test': True}
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertTrue(result['result'])
    
    def test_11_get_analytics(self):
        """Test retrieving analytics"""
        # First create a prompt and record analytics
        create_result = self.module.process({
            'operation': 'create_prompt',
            'params': {
                'prompt_text': 'Test prompt for analytics retrieval',
                'prompt_type': 'test',
                'prompt_version': '1.0'
            }
        })
        
        prompt_id = create_result['result']
        
        # Record multiple analytics
        for i in range(3):
            self.module.process({
                'operation': 'record_analytics',
                'params': {
                    'prompt_id': prompt_id,
                    'metric_name': f'metric_{i+1}',
                    'metric_value': 10.0 + i,
                    'metric_unit': 'score'
                }
            })
        
        # Get analytics for the prompt
        result = self.module.process({
            'operation': 'get_analytics',
            'params': {'prompt_id': prompt_id, 'limit': 10}
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIsInstance(result['result'], list)
        self.assertEqual(len(result['result']), 3)
        
        # Test getting analytics by metric name
        metric_result = self.module.process({
            'operation': 'get_analytics',
            'params': {'metric_name': 'metric_1', 'limit': 10}
        })
        
        self.assertEqual(metric_result['status'], 'success')
        self.assertIsInstance(metric_result['result'], list)
    
    def test_12_search_prompts(self):
        """Test searching prompts"""
        # Create multiple prompts with different content
        prompts = [
            {'text': 'Python programming guide', 'type': 'technical'},
            {'text': 'Creative writing tips', 'type': 'creative'},
            {'text': 'Data analysis tutorial', 'type': 'technical'},
            {'text': 'Story writing workshop', 'type': 'creative'}
        ]
        
        for prompt in prompts:
            self.module.process({
                'operation': 'create_prompt',
                'params': {
                    'prompt_text': prompt['text'],
                    'prompt_type': prompt['type'],
                    'prompt_version': '1.0',
                    'tags': f"test,{prompt['type']}"
                }
            })
        
        # Search by query
        result = self.module.process({
            'operation': 'search_prompts',
            'params': {'query': 'programming', 'limit': 10}
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIsInstance(result['result'], list)
        
        # Search by type
        type_result = self.module.process({
            'operation': 'search_prompts',
            'params': {'prompt_type': 'technical', 'limit': 10}
        })
        
        self.assertEqual(type_result['status'], 'success')
        self.assertIsInstance(type_result['result'], list)
        
        # Search by tags
        tag_result = self.module.process({
            'operation': 'search_prompts',
            'params': {'tags': 'creative', 'limit': 10}
        })
        
        self.assertEqual(tag_result['status'], 'success')
        self.assertIsInstance(tag_result['result'], list)
    
    def test_13_get_prompt_stats(self):
        """Test getting prompt statistics"""
        # Create some test data first
        self.module.process({
            'operation': 'generate_test_data',
            'params': {'num_prompts': 10}
        })
        
        # Get stats
        result = self.module.process({
            'operation': 'get_prompt_stats'
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIsInstance(result['result'], dict)
        self.assertIn('total_prompts', result['result'])
        self.assertIn('total_outcomes', result['result'])
        self.assertIn('avg_success_score', result['result'])
        self.assertIn('avg_quality_score', result['result'])
    
    def test_14_generate_test_data(self):
        """Test generating test data"""
        result = self.module.process({
            'operation': 'generate_test_data',
            'params': {'num_prompts': 5}
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIn('Generated 5 test prompts', result['result'])
        
        # Verify data was created
        stats_result = self.module.process({
            'operation': 'get_prompt_stats'
        })
        
        self.assertGreater(stats_result['result']['total_prompts'], 0)
        self.assertGreater(stats_result['result']['total_outcomes'], 0)
    
    def test_15_invalid_operation(self):
        """Test handling of invalid operations"""
        result = self.module.process({
            'operation': 'invalid_operation',
            'params': {}
        })
        
        self.assertEqual(result['status'], 'error')
        self.assertIn('Unknown operation', result['error'])
        self.assertIn('available_operations', result)
    
    def test_16_missing_prompt_id(self):
        """Test handling of missing prompt ID"""
        result = self.module.process({
            'operation': 'get_prompt',
            'params': {}
        })
        
        self.assertEqual(result['status'], 'error')
    
    def test_17_empty_prompt_text(self):
        """Test handling of empty prompt text"""
        result = self.module.process({
            'operation': 'create_prompt',
            'params': {
                'prompt_text': '',
                'prompt_type': 'test'
            }
        })
        
        # Should still work but with empty text
        self.assertEqual(result['status'], 'success')
    
    def test_18_large_prompt_text(self):
        """Test handling of large prompt text"""
        large_text = "A" * 10000  # 10KB text
        
        result = self.module.process({
            'operation': 'create_prompt',
            'params': {
                'prompt_text': large_text,
                'prompt_type': 'test',
                'prompt_version': '1.0'
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIsNotNone(result['result'])
    
    def test_19_special_characters(self):
        """Test handling of special characters in prompt text"""
        special_text = "Test prompt with special chars: !@#$%^&*()_+-=[]{}|;':\",./<>?"
        
        result = self.module.process({
            'operation': 'create_prompt',
            'params': {
                'prompt_text': special_text,
                'prompt_type': 'test',
                'prompt_version': '1.0'
            }
        })
        
        self.assertEqual(result['status'], 'success')
        
        # Verify the text was stored correctly
        prompt_id = result['result']
        get_result = self.module.process({
            'operation': 'get_prompt',
            'params': {'prompt_id': prompt_id}
        })
        
        self.assertEqual(get_result['result']['prompt_text'], special_text)
    
    def test_20_unicode_characters(self):
        """Test handling of unicode characters"""
        unicode_text = "Test prompt with unicode: 🚀🌟💡🎯📊"
        
        result = self.module.process({
            'operation': 'create_prompt',
            'params': {
                'prompt_text': unicode_text,
                'prompt_type': 'test',
                'prompt_version': '1.0'
            }
        })
        
        self.assertEqual(result['status'], 'success')
        
        # Verify the text was stored correctly
        prompt_id = result['result']
        get_result = self.module.process({
            'operation': 'get_prompt',
            'params': {'prompt_id': prompt_id}
        })
        
        self.assertEqual(get_result['result']['prompt_text'], unicode_text)
    
    def test_21_complex_metadata(self):
        """Test handling of complex metadata"""
        complex_metadata = {
            'nested': {
                'level1': {
                    'level2': ['item1', 'item2', 'item3'],
                    'numbers': [1, 2, 3, 4, 5]
                }
            },
            'boolean': True,
            'null_value': None,
            'float_value': 3.14159
        }
        
        result = self.module.process({
            'operation': 'create_prompt',
            'params': {
                'prompt_text': 'Test prompt with complex metadata',
                'prompt_type': 'test',
                'prompt_version': '1.0',
                'metadata': complex_metadata
            }
        })
        
        self.assertEqual(result['status'], 'success')
        
        # Verify metadata was stored correctly
        prompt_id = result['result']
        get_result = self.module.process({
            'operation': 'get_prompt',
            'params': {'prompt_id': prompt_id}
        })
        
        stored_metadata = json.loads(get_result['result']['metadata'])
        self.assertEqual(stored_metadata, complex_metadata)
    
    def test_22_module_test_method(self):
        """Test the module's built-in test method"""
        test_result = self.module.test()
        
        self.assertIn('passed', test_result)
        self.assertIn('failed', test_result)
        self.assertIn('total', test_result)
        self.assertIn('results', test_result)
        
        # Should have at least 8 tests (based on the test method implementation)
        self.assertGreaterEqual(test_result['total'], 8)
        self.assertGreaterEqual(test_result['passed'], 6)  # Most should pass
    
    def test_23_schema_validation(self):
        """Test schema validation"""
        schema = self.module.get_schema()
        
        self.assertIn('input', schema)
        self.assertIn('output', schema)
        self.assertIn('properties', schema['input'])
        self.assertIn('properties', schema['output'])
        
        # Check that all operations are listed
        operations = schema['input']['properties']['operation']['enum']
        expected_operations = [
            'create_prompt', 'get_prompt', 'update_prompt', 'record_outcome',
            'get_outcomes', 'create_prompt_version', 'get_prompt_versions',
            'record_analytics', 'get_analytics', 'search_prompts', 'get_prompt_stats',
            'generate_test_data'
        ]
        
        for op in expected_operations:
            self.assertIn(op, operations)


if __name__ == '__main__':
    # Run the tests
    unittest.main(verbosity=2) 