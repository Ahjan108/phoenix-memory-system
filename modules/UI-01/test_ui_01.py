#!/usr/bin/env python3
"""
UI-01 Test Suite - Web Dashboard
Phoenix Memory System - Comprehensive Testing
"""

import json
import sys
import unittest
from unittest.mock import patch, MagicMock
import tempfile
import os

# Add the module directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from module import Module
from ui_01 import WebDashboard, generate_test_data


class TestWebDashboard(unittest.TestCase):
    """Test cases for WebDashboard class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.dashboard = WebDashboard(host='localhost', port=3001)
    
    def tearDown(self):
        """Clean up after tests"""
        if self.dashboard.is_running:
            self.dashboard.stop()
    
    def test_01_initialization(self):
        """Test dashboard initialization"""
        self.assertEqual(self.dashboard.host, 'localhost')
        self.assertEqual(self.dashboard.port, 3001)
        self.assertFalse(self.dashboard.is_running)
        self.assertIsNotNone(self.dashboard.mock_data)
    
    def test_02_mock_data_generation(self):
        """Test mock data generation"""
        data = self.dashboard.mock_data
        self.assertIn('memories', data)
        self.assertIn('rules', data)
        self.assertIn('conflicts', data)
        self.assertIn('patterns', data)
        self.assertIn('alerts', data)
        
        # Check data structure
        self.assertIsInstance(data['memories'], list)
        self.assertIsInstance(data['rules'], list)
        self.assertIsInstance(data['conflicts'], list)
        self.assertIsInstance(data['patterns'], list)
        self.assertIsInstance(data['alerts'], list)
    
    def test_03_get_status(self):
        """Test get_status method"""
        status = self.dashboard.get_status()
        self.assertIn('running', status)
        self.assertIn('host', status)
        self.assertIn('port', status)
        self.assertIn('url', status)
        self.assertEqual(status['host'], 'localhost')
        self.assertEqual(status['port'], 3001)
    
    def test_04_get_analytics(self):
        """Test get_analytics method"""
        analytics = self.dashboard.get_analytics()
        self.assertIn('total_memories', analytics)
        self.assertIn('active_rules', analytics)
        self.assertIn('conflicts', analytics)
        self.assertIn('patterns', analytics)
        
        # Test with filters
        analytics_with_filters = self.dashboard.get_analytics(filters={'recent': True})
        self.assertIn('recent_activity', analytics_with_filters)
    
    def test_05_search_memories(self):
        """Test search_memories method"""
        # Test empty search
        result = self.dashboard.search_memories()
        self.assertIn('memories', result)
        self.assertIn('total', result)
        
        # Test with query
        result = self.dashboard.search_memories(query='Phoenix')
        self.assertIn('memories', result)
        self.assertIn('query', result)
        self.assertEqual(result['query'], 'Phoenix')
        
        # Test with limit and offset
        result = self.dashboard.search_memories(query='', limit=5, offset=0)
        self.assertLessEqual(len(result['memories']), 5)
    
    def test_06_get_alerts(self):
        """Test get_alerts method"""
        alerts = self.dashboard.get_alerts()
        self.assertIn('alerts', alerts)
        self.assertIn('total', alerts)
        self.assertIn('unread', alerts)
        
        # Test with specific types
        alerts = self.dashboard.get_alerts(types=['warning'])
        self.assertIn('alerts', alerts)
    
    def test_07_update_data(self):
        """Test update_data method"""
        test_data = {
            'memories': [{'id': 999, 'title': 'Test', 'content': 'Test content'}],
            'alerts': [{'id': 999, 'type': 'test', 'message': 'Test alert'}]
        }
        
        result = self.dashboard.update_data(data=test_data)
        self.assertIn('status', result)
        self.assertIn('data_count', result)
    
    def test_08_start_stop_dashboard(self):
        """Test dashboard start and stop"""
        # Test start
        result = self.dashboard.start()
        self.assertIn('status', result)
        
        # Test stop
        result = self.dashboard.stop()
        self.assertIn('status', result)
    
    def test_09_error_handling(self):
        """Test error handling"""
        # Test with invalid data
        result = self.dashboard.update_data(data=None)
        self.assertIn('status', result)
    
    def test_10_data_integrity(self):
        """Test data integrity"""
        # Verify memory structure
        for memory in self.dashboard.mock_data['memories']:
            self.assertIn('id', memory)
            self.assertIn('title', memory)
            self.assertIn('content', memory)
            self.assertIn('created_at', memory)
        
        # Verify rule structure
        for rule in self.dashboard.mock_data['rules']:
            self.assertIn('id', rule)
            self.assertIn('name', rule)
            self.assertIn('status', rule)
        
        # Verify alert structure
        for alert in self.dashboard.mock_data['alerts']:
            self.assertIn('id', alert)
            self.assertIn('type', alert)
            self.assertIn('message', alert)


class TestModule(unittest.TestCase):
    """Test cases for Module class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.module = Module()
    
    def tearDown(self):
        """Clean up after tests"""
        self.module.close()
    
    def test_01_module_initialization(self):
        """Test module initialization"""
        self.assertEqual(self.module.name, "UI-01")
        self.assertEqual(self.module.version, "1.0.0")
        self.assertIn(self.module.status, ["ready", "error", "initialized"])
    
    def test_02_health_check(self):
        """Test health check"""
        health = self.module.health_check()
        self.assertIn('status', health)
        self.assertIn('module', health)
        self.assertIn('version', health)
        self.assertEqual(health['module'], 'UI-01')
        self.assertEqual(health['version'], '1.0.0')
    
    def test_03_get_schema(self):
        """Test schema generation"""
        schema = self.module.get_schema()
        self.assertIn('input', schema)
        self.assertIn('output', schema)
        self.assertIn('properties', schema['input'])
        self.assertIn('properties', schema['output'])
    
    def test_04_process_operations(self):
        """Test process method with various operations"""
        operations = [
            'start_dashboard',
            'stop_dashboard',
            'get_dashboard_status',
            'update_dashboard_data',
            'get_analytics',
            'search_memories',
            'get_alerts'
        ]
        
        for operation in operations:
            result = self.module.process({'operation': operation})
            self.assertIn('status', result)
            self.assertIn('operation', result)
    
    def test_05_invalid_operation(self):
        """Test invalid operation handling"""
        result = self.module.process({'operation': 'invalid_operation'})
        self.assertEqual(result['status'], 'error')
        self.assertIn('error', result)
    
    def test_06_configuration_loading(self):
        """Test configuration loading"""
        # Test with non-existent config
        module_with_config = Module("nonexistent_config.json")
        self.assertIn(module_with_config.status, ["ready", "error"])
    
    def test_07_context_manager(self):
        """Test context manager functionality"""
        with Module() as module:
            self.assertEqual(module.name, "UI-01")
            health = module.health_check()
            self.assertIn('status', health)
    
    def test_08_parameter_handling(self):
        """Test parameter handling in process method"""
        result = self.module.process({
            'operation': 'search_memories',
            'params': {'query': 'test', 'limit': 10}
        })
        self.assertIn('status', result)
    
    def test_09_error_response_format(self):
        """Test error response format"""
        result = self.module.process({'operation': 'invalid_op'})
        self.assertEqual(result['status'], 'error')
        self.assertIn('error', result)
    
    def test_10_module_properties(self):
        """Test module properties"""
        self.assertTrue(hasattr(self.module, 'name'))
        self.assertTrue(hasattr(self.module, 'version'))
        self.assertTrue(hasattr(self.module, 'status'))
        self.assertTrue(hasattr(self.module, 'dashboard'))


class TestIntegration(unittest.TestCase):
    """Integration tests"""
    
    def test_01_module_dashboard_integration(self):
        """Test integration between Module and WebDashboard"""
        module = Module()
        
        # Test dashboard operations through module
        result = module.process({'operation': 'get_dashboard_status'})
        self.assertIn('status', result)
        
        result = module.process({'operation': 'get_analytics'})
        self.assertIn('status', result)
        
        module.close()
    
    def test_02_data_flow(self):
        """Test data flow through the system"""
        module = Module()
        
        # Update data
        result = module.process({
            'operation': 'update_dashboard_data',
            'params': {'data': {'memories': [{'id': 999, 'title': 'Test'}]}}
        })
        self.assertIn('status', result)
        
        # Get analytics
        result = module.process({'operation': 'get_analytics'})
        self.assertIn('status', result)
        
        module.close()
    
    def test_03_search_functionality(self):
        """Test search functionality through module"""
        module = Module()
        
        result = module.process({
            'operation': 'search_memories',
            'params': {'query': 'Phoenix'}
        })
        self.assertIn('status', result)
        
        module.close()


class TestEdgeCases(unittest.TestCase):
    """Edge case tests"""
    
    def test_01_empty_input(self):
        """Test empty input handling"""
        module = Module()
        
        try:
            result = module.process({})
            self.assertIn('status', result)
        except Exception as e:
            self.fail(f"Should handle empty input gracefully: {e}")
        
        module.close()
    
    def test_02_missing_operation(self):
        """Test missing operation handling"""
        module = Module()
        
        result = module.process({'params': {'test': 'value'}})
        self.assertIn('status', result)
        
        module.close()
    
    def test_03_large_data_handling(self):
        """Test large data handling"""
        module = Module()
        
        large_data = {
            'memories': [{'id': i, 'title': f'Memory {i}', 'content': 'Content'} for i in range(1000)]
        }
        
        result = module.process({
            'operation': 'update_dashboard_data',
            'params': {'data': large_data}
        })
        self.assertIn('status', result)
        
        module.close()
    
    def test_04_concurrent_access(self):
        """Test concurrent access handling"""
        module = Module()
        
        import threading
        import time
        
        def worker():
            for _ in range(10):
                result = module.process({'operation': 'get_dashboard_status'})
                self.assertIn('status', result)
                time.sleep(0.01)
        
        threads = [threading.Thread(target=worker) for _ in range(5)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        
        module.close()


class TestPerformance(unittest.TestCase):
    """Performance tests"""
    
    def test_01_response_time(self):
        """Test response time for common operations"""
        module = Module()
        
        import time
        
        operations = ['get_dashboard_status', 'get_analytics', 'get_alerts']
        
        for operation in operations:
            start_time = time.time()
            result = module.process({'operation': operation})
            end_time = time.time()
            
            self.assertIn('status', result)
            self.assertLess(end_time - start_time, 1.0)  # Should respond within 1 second
        
        module.close()
    
    def test_02_memory_usage(self):
        """Test memory usage"""
        module = Module()
        
        # Perform multiple operations
        for _ in range(100):
            result = module.process({'operation': 'get_dashboard_status'})
            self.assertIn('status', result)
        
        module.close()


def run_tests():
    """Run all tests and return results"""
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test classes
    test_classes = [
        TestWebDashboard,
        TestModule,
        TestIntegration,
        TestEdgeCases,
        TestPerformance
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    return {
        'passed': result.testsRun - len(result.failures) - len(result.errors),
        'failed': len(result.failures) + len(result.errors),
        'total': result.testsRun
    }


if __name__ == "__main__":
    print("Running UI-01 Web Dashboard Tests...")
    results = run_tests()
    print(f"\nTest Results:")
    print(f"Passed: {results['passed']}")
    print(f"Failed: {results['failed']}")
    print(f"Total: {results['total']}")
    
    if results['failed'] == 0:
        print("✅ All tests passed!")
    else:
        print("❌ Some tests failed!")
        sys.exit(1) 