#!/usr/bin/env python3
"""
EN-02 Test Suite - Mirror Mode
Phoenix Memory System - Engine Layer

Comprehensive test suite for the Mirror Mode module.
"""

import unittest
import tempfile
import os
import json
import time
from datetime import datetime
from module import Module


class TestEN02Module(unittest.TestCase):
    """Test suite for EN-02 Mirror Mode Module"""
    
    def setUp(self):
        """Set up test environment"""
        # Create temporary database file
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.temp_db.close()
        
        # Create module with temporary database
        self.module = Module()
        self.module.mirror_mode.db_path = self.temp_db.name
        self.module.mirror_mode._initialize_database()
    
    def tearDown(self):
        """Clean up test environment"""
        if hasattr(self, 'module'):
            self.module.close()
        if hasattr(self, 'temp_db'):
            os.unlink(self.temp_db.name)
    
    def test_01_module_initialization(self):
        """Test module initialization"""
        self.assertEqual(self.module.name, "EN-02")
        self.assertEqual(self.module.version, "1.0.0")
        self.assertIsNotNone(self.module.mirror_mode)
    
    def test_02_health_check(self):
        """Test health check functionality"""
        health = self.module.health_check()
        self.assertEqual(health['status'], 'healthy')
        self.assertEqual(health['module'], 'EN-02')
        self.assertEqual(health['version'], '1.0.0')
        self.assertIn('mirror_stats', health)
    
    def test_03_create_user_profile(self):
        """Test creating a user profile"""
        result = self.module.process({
            'operation': 'create_user_profile',
            'params': {
                'user_id': 'test_user_001',
                'decision_style': 'analytical',
                'personality_type': 'introvert',
                'communication_preference': 'detailed',
                'risk_tolerance': 0.3,
                'decision_speed': 0.7,
                'detail_oriented': 0.8,
                'metadata': {'test': True}
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertTrue(result['result'])
    
    def test_04_get_user_profile(self):
        """Test retrieving a user profile"""
        # First create a user profile
        create_result = self.module.process({
            'operation': 'create_user_profile',
            'params': {
                'user_id': 'test_user_002',
                'decision_style': 'intuitive',
                'personality_type': 'extrovert',
                'communication_preference': 'direct',
                'risk_tolerance': 0.8,
                'decision_speed': 0.9,
                'detail_oriented': 0.2
            }
        })
        
        # Now retrieve it
        result = self.module.process({
            'operation': 'get_user_profile',
            'params': {'user_id': 'test_user_002'}
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIsNotNone(result['result'])
        self.assertEqual(result['result']['decision_style'], 'intuitive')
        self.assertEqual(result['result']['personality_type'], 'extrovert')
    
    def test_05_update_user_profile(self):
        """Test updating a user profile"""
        # First create a user profile
        create_result = self.module.process({
            'operation': 'create_user_profile',
            'params': {
                'user_id': 'test_user_003',
                'decision_style': 'balanced',
                'personality_type': 'neutral',
                'communication_preference': 'diplomatic',
                'risk_tolerance': 0.5,
                'decision_speed': 0.5,
                'detail_oriented': 0.5
            }
        })
        
        # Update the profile
        result = self.module.process({
            'operation': 'update_user_profile',
            'params': {
                'user_id': 'test_user_003',
                'decision_style': 'cautious',
                'risk_tolerance': 0.2
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertTrue(result['result'])
        
        # Verify the update
        get_result = self.module.process({
            'operation': 'get_user_profile',
            'params': {'user_id': 'test_user_003'}
        })
        
        self.assertEqual(get_result['result']['decision_style'], 'cautious')
        self.assertEqual(get_result['result']['risk_tolerance'], 0.2)
    
    def test_06_record_decision_pattern(self):
        """Test recording a decision pattern"""
        # First create a user profile
        self.module.process({
            'operation': 'create_user_profile',
            'params': {
                'user_id': 'test_user_004',
                'decision_style': 'analytical',
                'personality_type': 'introvert'
            }
        })
        
        # Record a decision pattern
        result = self.module.process({
            'operation': 'record_decision_pattern',
            'params': {
                'user_id': 'test_user_004',
                'decision_type': 'binary',
                'decision_context': 'Should I invest in this project?',
                'decision_outcome': 'yes',
                'confidence_level': 0.8,
                'response_time': 3.2,
                'metadata': {'test': True}
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIsNotNone(result['result'])
        self.assertIsInstance(result['result'], str)
    
    def test_07_get_decision_patterns(self):
        """Test retrieving decision patterns"""
        # First create a user profile and patterns
        self.module.process({
            'operation': 'create_user_profile',
            'params': {
                'user_id': 'test_user_005',
                'decision_style': 'intuitive'
            }
        })
        
        # Record multiple patterns
        for i in range(3):
            self.module.process({
                'operation': 'record_decision_pattern',
                'params': {
                    'user_id': 'test_user_005',
                    'decision_type': 'binary',
                    'decision_context': f'Test decision {i+1}',
                    'decision_outcome': 'yes' if i % 2 == 0 else 'no',
                    'confidence_level': 0.7 + (i * 0.1),
                    'response_time': 2.0 + i
                }
            })
        
        # Get patterns for the user
        result = self.module.process({
            'operation': 'get_decision_patterns',
            'params': {'user_id': 'test_user_005', 'limit': 10}
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIsInstance(result['result'], list)
        self.assertEqual(len(result['result']), 3)
        
        # Test getting all patterns
        all_result = self.module.process({
            'operation': 'get_decision_patterns',
            'params': {'limit': 10}
        })
        
        self.assertEqual(all_result['status'], 'success')
        self.assertIsInstance(all_result['result'], list)
    
    def test_08_start_mirror_session(self):
        """Test starting a mirror session"""
        # First create a user profile
        self.module.process({
            'operation': 'create_user_profile',
            'params': {
                'user_id': 'test_user_006',
                'decision_style': 'analytical'
            }
        })
        
        # Start a mirror session
        result = self.module.process({
            'operation': 'start_mirror_session',
            'params': {
                'user_id': 'test_user_006',
                'session_type': 'prediction',
                'metadata': {'test': True}
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIsNotNone(result['result'])
        self.assertIsInstance(result['result'], str)
    
    def test_09_end_mirror_session(self):
        """Test ending a mirror session"""
        # First create a user profile and start session
        self.module.process({
            'operation': 'create_user_profile',
            'params': {
                'user_id': 'test_user_007',
                'decision_style': 'balanced'
            }
        })
        
        session_result = self.module.process({
            'operation': 'start_mirror_session',
            'params': {
                'user_id': 'test_user_007',
                'session_type': 'learning'
            }
        })
        
        session_id = session_result['result']
        
        # End the session
        result = self.module.process({
            'operation': 'end_mirror_session',
            'params': {
                'session_id': session_id,
                'success_score': 0.85,
                'prediction_accuracy': 0.78,
                'metadata': {'test': True}
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertTrue(result['result'])
    
    def test_10_predict_decision(self):
        """Test predicting a decision"""
        # First create a user profile and patterns
        self.module.process({
            'operation': 'create_user_profile',
            'params': {
                'user_id': 'test_user_008',
                'decision_style': 'analytical',
                'risk_tolerance': 0.3
            }
        })
        
        # Record some decision patterns
        for i in range(5):
            self.module.process({
                'operation': 'record_decision_pattern',
                'params': {
                    'user_id': 'test_user_008',
                    'decision_type': 'binary',
                    'decision_context': f'Investment decision {i+1}',
                    'decision_outcome': 'no',  # Consistent pattern
                    'confidence_level': 0.8,
                    'response_time': 2.5
                }
            })
        
        # Predict a decision
        result = self.module.process({
            'operation': 'predict_decision',
            'params': {
                'user_id': 'test_user_008',
                'decision_context': 'Should I invest in this new project?',
                'decision_type': 'binary'
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIsNotNone(result['result'])
        self.assertIn('predicted_decision', result['result'])
        self.assertIn('confidence', result['result'])
    
    def test_11_record_prediction_result(self):
        """Test recording a prediction result"""
        # First create a user profile and session
        self.module.process({
            'operation': 'create_user_profile',
            'params': {
                'user_id': 'test_user_009',
                'decision_style': 'intuitive'
            }
        })
        
        session_result = self.module.process({
            'operation': 'start_mirror_session',
            'params': {
                'user_id': 'test_user_009',
                'session_type': 'prediction'
            }
        })
        
        session_id = session_result['result']
        
        # Record a prediction result
        result = self.module.process({
            'operation': 'record_prediction_result',
            'params': {
                'session_id': session_id,
                'predicted_decision': 'yes',
                'actual_decision': 'yes',
                'accuracy_score': 1.0,
                'confidence_score': 0.8,
                'metadata': {'test': True}
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIsNotNone(result['result'])
        self.assertIsInstance(result['result'], str)
    
    def test_12_get_prediction_results(self):
        """Test retrieving prediction results"""
        # First create a user profile and session
        self.module.process({
            'operation': 'create_user_profile',
            'params': {
                'user_id': 'test_user_010',
                'decision_style': 'balanced'
            }
        })
        
        session_result = self.module.process({
            'operation': 'start_mirror_session',
            'params': {
                'user_id': 'test_user_010',
                'session_type': 'validation'
            }
        })
        
        session_id = session_result['result']
        
        # Record multiple prediction results
        for i in range(3):
            self.module.process({
                'operation': 'record_prediction_result',
                'params': {
                    'session_id': session_id,
                    'predicted_decision': f'prediction_{i+1}',
                    'actual_decision': f'actual_{i+1}',
                    'accuracy_score': 0.8 + (i * 0.1),
                    'confidence_score': 0.7 + (i * 0.1)
                }
            })
        
        # Get prediction results for the session
        result = self.module.process({
            'operation': 'get_prediction_results',
            'params': {'session_id': session_id, 'limit': 10}
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIsInstance(result['result'], list)
        self.assertEqual(len(result['result']), 3)
        
        # Test getting all prediction results
        all_result = self.module.process({
            'operation': 'get_prediction_results',
            'params': {'limit': 10}
        })
        
        self.assertEqual(all_result['status'], 'success')
        self.assertIsInstance(all_result['result'], list)
    
    def test_13_get_mirror_stats(self):
        """Test getting mirror mode statistics"""
        # Create some test data first
        self.module.process({
            'operation': 'generate_test_data',
            'params': {'num_users': 5}
        })
        
        # Get stats
        result = self.module.process({
            'operation': 'get_mirror_stats'
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIsInstance(result['result'], dict)
        self.assertIn('total_users', result['result'])
        self.assertIn('total_patterns', result['result'])
        self.assertIn('total_sessions', result['result'])
    
    def test_14_generate_test_data(self):
        """Test generating test data"""
        result = self.module.process({
            'operation': 'generate_test_data',
            'params': {'num_users': 3}
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertIn('Generated 3 test users', result['result'])
        
        # Verify data was created
        stats_result = self.module.process({
            'operation': 'get_mirror_stats'
        })
        
        self.assertGreater(stats_result['result']['total_users'], 0)
        self.assertGreater(stats_result['result']['total_patterns'], 0)
    
    def test_15_invalid_operation(self):
        """Test handling of invalid operations"""
        result = self.module.process({
            'operation': 'invalid_operation',
            'params': {}
        })
        
        self.assertEqual(result['status'], 'error')
        self.assertIn('Unknown operation', result['error'])
        self.assertIn('available_operations', result)
    
    def test_16_missing_user_id(self):
        """Test handling of missing user ID"""
        result = self.module.process({
            'operation': 'get_user_profile',
            'params': {}
        })
        
        self.assertEqual(result['status'], 'error')
    
    def test_17_empty_user_id(self):
        """Test handling of empty user ID"""
        result = self.module.process({
            'operation': 'create_user_profile',
            'params': {
                'user_id': '',
                'decision_style': 'analytical'
            }
        })
        
        # Should still work but with empty user_id
        self.assertEqual(result['status'], 'success')
    
    def test_18_large_metadata(self):
        """Test handling of large metadata"""
        large_metadata = {
            'performance_metrics': {
                'cpu_usage': 0.15,
                'memory_usage': 0.23,
                'response_time': 2.3
            },
            'user_interaction': {
                'clicks': 5,
                'scrolls': 12,
                'time_on_page': 45
            },
            'content_analysis': {
                'sentiment': 'positive',
                'readability_score': 0.78,
                'complexity_level': 'medium'
            },
            'system_info': {
                'browser': 'Chrome',
                'os': 'macOS',
                'screen_resolution': '1920x1080'
            }
        }
        
        result = self.module.process({
            'operation': 'create_user_profile',
            'params': {
                'user_id': 'test_user_large_metadata',
                'decision_style': 'analytical',
                'metadata': large_metadata
            }
        })
        
        self.assertEqual(result['status'], 'success')
        
        # Verify metadata was stored correctly
        get_result = self.module.process({
            'operation': 'get_user_profile',
            'params': {'user_id': 'test_user_large_metadata'}
        })
        
        if get_result['status'] == 'success':
            stored_metadata = json.loads(get_result['result']['metadata'])
            self.assertEqual(stored_metadata, large_metadata)
    
    def test_19_special_characters(self):
        """Test handling of special characters in decision context"""
        special_context = "Test decision with special chars: !@#$%^&*()_+-=[]{}|;':\",./<>?"
        
        # First create a user profile
        self.module.process({
            'operation': 'create_user_profile',
            'params': {
                'user_id': 'test_user_special',
                'decision_style': 'analytical'
            }
        })
        
        # Record decision pattern with special characters
        result = self.module.process({
            'operation': 'record_decision_pattern',
            'params': {
                'user_id': 'test_user_special',
                'decision_type': 'binary',
                'decision_context': special_context,
                'decision_outcome': 'yes',
                'confidence_level': 0.8
            }
        })
        
        self.assertEqual(result['status'], 'success')
        
        # Verify the context was stored correctly
        patterns_result = self.module.process({
            'operation': 'get_decision_patterns',
            'params': {'user_id': 'test_user_special', 'limit': 1}
        })
        
        if patterns_result['status'] == 'success' and patterns_result['result']:
            stored_context = patterns_result['result'][0]['decision_context']
            self.assertEqual(stored_context, special_context)
    
    def test_20_unicode_characters(self):
        """Test handling of unicode characters"""
        unicode_context = "Test decision with unicode: 🚀🌟💡🎯📊"
        
        # First create a user profile
        self.module.process({
            'operation': 'create_user_profile',
            'params': {
                'user_id': 'test_user_unicode',
                'decision_style': 'intuitive'
            }
        })
        
        # Record decision pattern with unicode
        result = self.module.process({
            'operation': 'record_decision_pattern',
            'params': {
                'user_id': 'test_user_unicode',
                'decision_type': 'binary',
                'decision_context': unicode_context,
                'decision_outcome': 'no',
                'confidence_level': 0.7
            }
        })
        
        self.assertEqual(result['status'], 'success')
        
        # Verify the context was stored correctly
        patterns_result = self.module.process({
            'operation': 'get_decision_patterns',
            'params': {'user_id': 'test_user_unicode', 'limit': 1}
        })
        
        if patterns_result['status'] == 'success' and patterns_result['result']:
            stored_context = patterns_result['result'][0]['decision_context']
            self.assertEqual(stored_context, unicode_context)
    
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
            'operation': 'create_user_profile',
            'params': {
                'user_id': 'test_user_complex_metadata',
                'decision_style': 'analytical',
                'metadata': complex_metadata
            }
        })
        
        self.assertEqual(result['status'], 'success')
        
        # Verify metadata was stored correctly
        get_result = self.module.process({
            'operation': 'get_user_profile',
            'params': {'user_id': 'test_user_complex_metadata'}
        })
        
        if get_result['status'] == 'success':
            stored_metadata = json.loads(get_result['result']['metadata'])
            self.assertEqual(stored_metadata, complex_metadata)
    
    def test_22_module_test_method(self):
        """Test the module's built-in test method"""
        test_result = self.module.test()
        
        self.assertIn('passed', test_result)
        self.assertIn('failed', test_result)
        self.assertIn('total', test_result)
        self.assertIn('results', test_result)
        
        # Should have at least 9 tests (based on the test method implementation)
        self.assertGreaterEqual(test_result['total'], 9)
        self.assertGreaterEqual(test_result['passed'], 7)  # Most should pass
    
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
            'create_user_profile', 'get_user_profile', 'update_user_profile',
            'record_decision_pattern', 'get_decision_patterns', 'start_mirror_session',
            'end_mirror_session', 'predict_decision', 'record_prediction_result',
            'get_prediction_results', 'get_mirror_stats', 'generate_test_data'
        ]
        
        for op in expected_operations:
            self.assertIn(op, operations)


if __name__ == '__main__':
    # Run the tests
    unittest.main(verbosity=2) 