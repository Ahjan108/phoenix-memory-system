#!/usr/bin/env python3
"""
AI-09 Test Suite - Regression Guard
Phoenix Memory System - Quality Regression Detection Tests
"""

import unittest
import json
import tempfile
import os
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock

# Import the module to test
from ai_09 import RegressionGuard
from module import Module


class TestRegressionGuard(unittest.TestCase):
    """Test cases for RegressionGuard class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.regression_guard = RegressionGuard()
        self.test_data = [
            {"quality": 0.9, "timestamp": "2024-01-01T10:00:00Z"},
            {"quality": 0.85, "timestamp": "2024-01-01T11:00:00Z"},
            {"quality": 0.8, "timestamp": "2024-01-01T12:00:00Z"},
            {"quality": 0.75, "timestamp": "2024-01-01T13:00:00Z"},
            {"quality": 0.7, "timestamp": "2024-01-01T14:00:00Z"}
        ]
    
    def test_initialization(self):
        """Test RegressionGuard initialization"""
        guard = RegressionGuard()
        self.assertIsNotNone(guard)
        self.assertEqual(guard.alerts, [])
        self.assertEqual(guard.quality_history, [])
        self.assertIn('quality_drop', guard.thresholds)
        self.assertIn('confidence_min', guard.thresholds)
    
    def test_initialization_with_config(self):
        """Test RegressionGuard initialization with custom config"""
        config = {
            'thresholds': {
                'quality_drop': 0.15,
                'confidence_min': 0.8,
                'alert_cooldown_hours': 48
            }
        }
        guard = RegressionGuard(config)
        self.assertEqual(guard.thresholds['quality_drop'], 0.15)
        self.assertEqual(guard.thresholds['confidence_min'], 0.8)
    
    def test_detect_regression_no_data(self):
        """Test regression detection with no data"""
        result = self.regression_guard.detect_regression([])
        self.assertEqual(result['status'], 'no_data')
        self.assertEqual(result['regressions'], [])
    
    def test_detect_regression_insufficient_data(self):
        """Test regression detection with insufficient data"""
        result = self.regression_guard.detect_regression([{"quality": 0.8}])
        self.assertEqual(result['status'], 'insufficient_data')
        self.assertEqual(result['regressions'], [])
    
    def test_detect_regression_sudden_drop(self):
        """Test detection of sudden quality drop"""
        data = [
            {"quality": 0.9},
            {"quality": 0.7},  # 0.2 drop
            {"quality": 0.6}   # 0.1 drop
        ]
        result = self.regression_guard.detect_regression(data)
        
        self.assertEqual(result['status'], 'success')
        self.assertGreater(len(result['regressions']), 0)
        
        # Check first regression (0.2 drop)
        first_regression = result['regressions'][0]
        self.assertEqual(first_regression['type'], 'sudden_drop')
        self.assertAlmostEqual(first_regression['quality_drop'], 0.2, places=10)
        self.assertIn('severity', first_regression)
        self.assertIn('confidence', first_regression)
    
    def test_detect_regression_custom_threshold(self):
        """Test regression detection with custom threshold"""
        data = [
            {"quality": 0.9},
            {"quality": 0.8}  # 0.1 drop
        ]
        result = self.regression_guard.detect_regression(data, threshold=0.05)
        
        self.assertEqual(result['status'], 'success')
        self.assertGreater(len(result['regressions']), 0)
        
        regression = result['regressions'][0]
        self.assertAlmostEqual(regression['quality_drop'], 0.1, places=10)
    
    def test_detect_regression_no_regression(self):
        """Test regression detection when no regression occurs"""
        data = [
            {"quality": 0.8},
            {"quality": 0.85},  # Improvement
            {"quality": 0.82}   # Small drop, below threshold
        ]
        result = self.regression_guard.detect_regression(data, threshold=0.1)
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(len(result['regressions']), 0)
    
    def test_analyze_quality_trends_no_data(self):
        """Test quality trends analysis with no data"""
        result = self.regression_guard.analyze_quality_trends([])
        self.assertEqual(result['status'], 'no_data')
        self.assertEqual(result['trends'], [])
    
    def test_analyze_quality_trends_single_data_point(self):
        """Test quality trends analysis with single data point"""
        data = [{"quality": 0.8}]
        result = self.regression_guard.analyze_quality_trends(data)
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(len(result['trends']), 1)
        
        trend = result['trends'][0]
        self.assertEqual(trend['avg_quality'], 0.8)
        self.assertEqual(trend['min_quality'], 0.8)
        self.assertEqual(trend['max_quality'], 0.8)
        self.assertEqual(trend['data_points'], 1)
    
    def test_analyze_quality_trends_multiple_data_points(self):
        """Test quality trends analysis with multiple data points"""
        data = [
            {"quality": 0.9},
            {"quality": 0.85},
            {"quality": 0.8},
            {"quality": 0.75}
        ]
        result = self.regression_guard.analyze_quality_trends(data)
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(len(result['trends']), 1)
        
        trend = result['trends'][0]
        self.assertEqual(trend['avg_quality'], 0.825)
        self.assertEqual(trend['min_quality'], 0.75)
        self.assertEqual(trend['max_quality'], 0.9)
        self.assertEqual(trend['data_points'], 4)
        self.assertLess(trend['trend'], 0)  # Declining trend
        self.assertEqual(trend['trend_direction'], 'declining')
    
    def test_analyze_quality_trends_improving(self):
        """Test quality trends analysis with improving trend"""
        data = [
            {"quality": 0.7},
            {"quality": 0.75},
            {"quality": 0.8},
            {"quality": 0.85}
        ]
        result = self.regression_guard.analyze_quality_trends(data)
        
        trend = result['trends'][0]
        self.assertGreater(trend['trend'], 0)  # Improving trend
        self.assertEqual(trend['trend_direction'], 'improving')
    
    def test_analyze_quality_trends_stable(self):
        """Test quality trends analysis with stable trend"""
        data = [
            {"quality": 0.8},
            {"quality": 0.81},
            {"quality": 0.79},
            {"quality": 0.8}
        ]
        result = self.regression_guard.analyze_quality_trends(data)
        
        trend = result['trends'][0]
        self.assertAlmostEqual(trend['trend'], 0, places=2)  # Stable trend
        self.assertEqual(trend['trend_direction'], 'stable')
    
    def test_get_regression_alerts_empty(self):
        """Test getting regression alerts when none exist"""
        alerts = self.regression_guard.get_regression_alerts()
        self.assertEqual(alerts, [])
    
    def test_get_regression_alerts_with_filter(self):
        """Test getting regression alerts with severity filter"""
        # Add some test alerts
        self.regression_guard.alerts = [
            {"severity": "high", "description": "Test alert 1"},
            {"severity": "low", "description": "Test alert 2"},
            {"severity": "high", "description": "Test alert 3"}
        ]
        
        high_alerts = self.regression_guard.get_regression_alerts(severity_filter="high")
        self.assertEqual(len(high_alerts), 2)
        
        low_alerts = self.regression_guard.get_regression_alerts(severity_filter="low")
        self.assertEqual(len(low_alerts), 1)
    
    def test_validate_regression(self):
        """Test regression validation"""
        result = self.regression_guard.validate_regression(
            "test_123",
            {"confirmed": True}
        )
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['alert_id'], 'test_123')
        self.assertEqual(result['validation_result'], 'confirmed')
    
    def test_validate_regression_false_positive(self):
        """Test regression validation as false positive"""
        result = self.regression_guard.validate_regression(
            "test_456",
            {"confirmed": False}
        )
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['validation_result'], 'false_positive')
    
    def test_process_data_quality_data(self):
        """Test processing data with quality data"""
        data = {
            "quality_data": [
                {"quality": 0.9},
                {"quality": 0.7}
            ]
        }
        result = self.regression_guard.process_data(data)
        
        self.assertEqual(result['status'], 'success')
        self.assertIn('regressions', result)
    
    def test_process_data_trend_data(self):
        """Test processing data with trend data"""
        data = {
            "trend_data": [
                {"quality": 0.8},
                {"quality": 0.85},
                {"quality": 0.9}
            ]
        }
        result = self.regression_guard.process_data(data)
        
        self.assertEqual(result['status'], 'success')
        self.assertIn('trends', result)
    
    def test_process_data_unknown_format(self):
        """Test processing data with unknown format"""
        data = {"unknown": "format"}
        result = self.regression_guard.process_data(data)
        
        self.assertEqual(result['status'], 'error')
        self.assertIn('Unknown data format', result['error'])
    
    def test_cleanup(self):
        """Test cleanup functionality"""
        # Add some test data
        self.regression_guard.alerts = [{"test": "alert"}] * 150
        self.regression_guard.quality_history = [0.8] * 1500
        
        self.regression_guard.cleanup()
        
        # Should keep only last 100 alerts and 1000 metrics
        self.assertLessEqual(len(self.regression_guard.alerts), 100)
        self.assertLessEqual(len(self.regression_guard.quality_history), 1000)
    
    def test_get_statistics_empty(self):
        """Test getting statistics with no data"""
        stats = self.regression_guard.get_statistics()
        
        self.assertEqual(stats['status'], 'success')
        self.assertEqual(stats['total_alerts'], 0)
        self.assertEqual(stats['data_points'], 0)
        self.assertEqual(stats['average_quality'], 0.0)
    
    def test_get_statistics_with_data(self):
        """Test getting statistics with data"""
        # Add some test data
        self.regression_guard.alerts = [{"test": "alert"}] * 5
        self.regression_guard.quality_history = [0.8, 0.9, 0.7, 0.85, 0.75]
        
        stats = self.regression_guard.get_statistics()
        
        self.assertEqual(stats['status'], 'success')
        self.assertEqual(stats['total_alerts'], 5)
        self.assertEqual(stats['data_points'], 5)
        self.assertAlmostEqual(stats['average_quality'], 0.82, places=2)
    
    def test_error_handling_in_analyze_trends(self):
        """Test error handling in trend analysis"""
        with patch('statistics.mean', side_effect=Exception("Test error")):
            result = self.regression_guard.analyze_quality_trends([{"quality": 0.8}])
            
            self.assertEqual(result['status'], 'error')
            self.assertIn('error', result)


class TestModule(unittest.TestCase):
    """Test cases for Module class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.module = Module()
    
    def test_module_initialization(self):
        """Test Module initialization"""
        self.assertEqual(self.module.name, "AI-09")
        self.assertEqual(self.module.version, "1.0.0")
        self.assertEqual(self.module.status, "ready")
        self.assertIsNotNone(self.module.regression_guard)
    
    def test_health_check(self):
        """Test module health check"""
        health = self.module.health_check()
        
        self.assertEqual(health['status'], 'healthy')
        self.assertEqual(health['module'], 'AI-09')
        self.assertEqual(health['version'], '1.0.0')
        self.assertEqual(health['regression_guard_status'], 'ready')
    
    def test_process_detect_regression(self):
        """Test processing detect_regression operation"""
        input_data = {
            "operation": "detect_regression",
            "params": {
                "data": [{"quality": 0.9}, {"quality": 0.7}],
                "threshold": 0.1
            }
        }
        
        result = self.module.process(input_data)
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['operation'], 'detect_regression')
        self.assertIn('result', result)
    
    def test_process_analyze_quality_trends(self):
        """Test processing analyze_quality_trends operation"""
        input_data = {
            "operation": "analyze_quality_trends",
            "params": {
                "data": [{"quality": 0.8}, {"quality": 0.85}, {"quality": 0.9}],
                "time_window": "7d"
            }
        }
        
        result = self.module.process(input_data)
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['operation'], 'analyze_quality_trends')
        self.assertIn('result', result)
    
    def test_process_get_regression_alerts(self):
        """Test processing get_regression_alerts operation"""
        input_data = {
            "operation": "get_regression_alerts",
            "params": {}
        }
        
        result = self.module.process(input_data)
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['operation'], 'get_regression_alerts')
        self.assertIn('result', result)
    
    def test_process_validate_regression(self):
        """Test processing validate_regression operation"""
        input_data = {
            "operation": "validate_regression",
            "params": {
                "regression_id": "test_123",
                "validation_data": {"confirmed": True}
            }
        }
        
        result = self.module.process(input_data)
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['operation'], 'validate_regression')
        self.assertIn('result', result)
    
    def test_process_unknown_operation(self):
        """Test processing unknown operation"""
        input_data = {
            "operation": "unknown_operation",
            "params": {}
        }
        
        result = self.module.process(input_data)
        
        self.assertEqual(result['status'], 'error')
        self.assertIn('Unknown operation', result['error'])
        self.assertIn('available_operations', result)
    
    def test_get_schema(self):
        """Test getting module schema"""
        schema = self.module.get_schema()
        
        self.assertIn('input', schema)
        self.assertIn('output', schema)
        self.assertIn('properties', schema['input'])
        self.assertIn('properties', schema['output'])
    
    def test_internal_processing(self):
        """Test internal processing"""
        result = self.module._process_internal({"test": "data"})
        self.assertIsNotNone(result)
    
    def test_module_properties(self):
        """Test module properties"""
        self.assertEqual(self.module.name, "AI-09")
        self.assertEqual(self.module.version, "1.0.0")
    
    def test_config_loading(self):
        """Test config loading with non-existent file"""
        module_with_config = Module("nonexistent_config.json")
        self.assertEqual(module_with_config.config, {})
    
    def test_close(self):
        """Test module cleanup"""
        self.module.close()
        self.assertEqual(self.module.status, "closed")
    
    def test_context_manager(self):
        """Test module as context manager"""
        with Module() as module:
            self.assertEqual(module.status, "ready")
        self.assertEqual(module.status, "closed")


class TestIntegration(unittest.TestCase):
    """Integration tests for AI-09 module"""
    
    def test_full_regression_detection_workflow(self):
        """Test complete regression detection workflow"""
        module = Module()
        
        # 1. Health check
        health = module.health_check()
        self.assertEqual(health['status'], 'healthy')
        
        # 2. Detect regression
        regression_data = {
            "operation": "detect_regression",
            "params": {
                "data": [
                    {"quality": 0.9, "timestamp": "2024-01-01T10:00:00Z"},
                    {"quality": 0.85, "timestamp": "2024-01-01T11:00:00Z"},
                    {"quality": 0.7, "timestamp": "2024-01-01T12:00:00Z"}
                ],
                "threshold": 0.1
            }
        }
        
        result = module.process(regression_data)
        self.assertEqual(result['status'], 'success')
        
        # 3. Analyze trends
        trend_data = {
            "operation": "analyze_quality_trends",
            "params": {
                "data": [
                    {"quality": 0.8, "timestamp": "2024-01-01T10:00:00Z"},
                    {"quality": 0.85, "timestamp": "2024-01-01T11:00:00Z"},
                    {"quality": 0.9, "timestamp": "2024-01-01T12:00:00Z"}
                ],
                "time_window": "7d"
            }
        }
        
        result = module.process(trend_data)
        self.assertEqual(result['status'], 'success')
        
        # 4. Get alerts
        alert_data = {
            "operation": "get_regression_alerts",
            "params": {}
        }
        
        result = module.process(alert_data)
        self.assertEqual(result['status'], 'success')
        
        # 5. Validate regression
        validation_data = {
            "operation": "validate_regression",
            "params": {
                "regression_id": "test_123",
                "validation_data": {"confirmed": True}
            }
        }
        
        result = module.process(validation_data)
        self.assertEqual(result['status'], 'success')
        
        # 6. Run tests
        test_result = module.test()
        self.assertIn('passed', test_result)
        self.assertIn('failed', test_result)
        
        # 7. Cleanup
        module.close()
        self.assertEqual(module.status, "closed")


if __name__ == '__main__':
    # Run the tests
    unittest.main(verbosity=2) 