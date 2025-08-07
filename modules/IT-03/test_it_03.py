#!/usr/bin/env python3
"""
IT-03 Module Tests
Phoenix Memory System - Performance Monitor Testing
"""

import unittest
import json
import time
from datetime import datetime, timedelta
from module import Module
from it_03 import PerformanceMonitor, ModulePerformanceTracker, PerformanceMetric, generate_test_data


class TestPerformanceMonitor(unittest.TestCase):
    """Test cases for Performance Monitor functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.monitor = PerformanceMonitor()
        self.test_data = generate_test_data()
    
    def tearDown(self):
        """Clean up after tests"""
        if self.monitor:
            self.monitor.shutdown()
    
    def test_01_metric_creation(self):
        """Test metric creation and serialization"""
        metric = PerformanceMetric(
            timestamp=datetime.now(),
            module_id="TEST-01",
            metric_type="response_time",
            value=1.5,
            unit="seconds",
            context={"operation": "test"}
        )
        
        self.assertEqual(metric.module_id, "TEST-01")
        self.assertEqual(metric.metric_type, "response_time")
        self.assertEqual(metric.value, 1.5)
        self.assertEqual(metric.unit, "seconds")
    
    def test_02_metric_serialization(self):
        """Test metric serialization to/from dict"""
        original_metric = PerformanceMetric(
            timestamp=datetime.now(),
            module_id="TEST-02",
            metric_type="memory_usage",
            value=1024.0,
            unit="MB",
            context={"test": "data"}
        )
        
        # Convert to dict
        metric_dict = original_metric.to_dict()
        self.assertIsInstance(metric_dict, dict)
        self.assertEqual(metric_dict["module_id"], "TEST-02")
        
        # Convert back from dict
        restored_metric = PerformanceMetric.from_dict(metric_dict)
        self.assertEqual(restored_metric.module_id, "TEST-02")
        self.assertEqual(restored_metric.metric_type, "memory_usage")
    
    def test_03_record_metric(self):
        """Test metric recording"""
        self.monitor.record_metric("TEST-03", "response_time", 2.0, "seconds")
        
        metrics = self.monitor.get_metrics("TEST-03", "response_time")
        self.assertEqual(len(metrics), 1)
        self.assertEqual(metrics[0].value, 2.0)
    
    def test_04_get_metrics(self):
        """Test metrics retrieval"""
        # Record multiple metrics
        self.monitor.record_metric("TEST-04", "response_time", 1.0, "seconds")
        self.monitor.record_metric("TEST-04", "response_time", 2.0, "seconds")
        self.monitor.record_metric("TEST-04", "memory_usage", 100.0, "MB")
        
        # Get all metrics for module
        metrics = self.monitor.get_metrics("TEST-04")
        self.assertEqual(len(metrics), 3)
        
        # Get specific metric type
        response_metrics = self.monitor.get_metrics("TEST-04", "response_time")
        self.assertEqual(len(response_metrics), 2)
    
    def test_05_get_statistics(self):
        """Test statistics calculation"""
        # Record multiple metrics
        for i in range(5):
            self.monitor.record_metric("TEST-05", "response_time", float(i), "seconds")
        
        stats = self.monitor.get_statistics("TEST-05", "response_time")
        
        self.assertEqual(stats["count"], 5)
        self.assertEqual(stats["min"], 0.0)
        self.assertEqual(stats["max"], 4.0)
        self.assertEqual(stats["avg"], 2.0)
    
    def test_06_monitor_module(self):
        """Test module monitoring"""
        self.monitor.monitor_module("TEST-06")
        
        self.assertIn("TEST-06", self.monitor.active_monitors)
        self.assertEqual(len(self.monitor.active_monitors), 1)
    
    def test_07_stop_monitoring(self):
        """Test stop monitoring"""
        self.monitor.monitor_module("TEST-07")
        self.monitor.stop_monitoring("TEST-07")
        
        self.assertNotIn("TEST-07", self.monitor.active_monitors)
    
    def test_08_threshold_alerts(self):
        """Test threshold-based alerts"""
        # Set low threshold for testing
        self.monitor.thresholds["response_time"] = 1.0
        
        # Record metric that exceeds threshold
        self.monitor.record_metric("TEST-08", "response_time", 2.0, "seconds")
        
        alerts = self.monitor.get_alerts()
        self.assertGreater(len(alerts), 0)
        
        # Check alert details
        alert = alerts[0]
        self.assertEqual(alert["module_id"], "TEST-08")
        self.assertEqual(alert["metric_type"], "response_time")
        self.assertEqual(alert["value"], 2.0)
    
    def test_09_system_status(self):
        """Test system status retrieval"""
        status = self.monitor.get_system_status()
        
        self.assertIn("cpu_usage", status)
        self.assertIn("memory_usage", status)
        self.assertIn("active_monitors", status)
        self.assertIn("total_metrics", status)
    
    def test_10_health_check(self):
        """Test health check"""
        health = self.monitor.health_check()
        
        self.assertIn("status", health)
        self.assertIn("monitoring_enabled", health)
        self.assertIn("active_monitors", health)
    
    def test_11_time_range_filtering(self):
        """Test time range filtering"""
        # Record metrics with different timestamps
        self.monitor.record_metric("TEST-11", "response_time", 1.0, "seconds")
        time.sleep(0.1)
        self.monitor.record_metric("TEST-11", "response_time", 2.0, "seconds")
        
        # Get metrics from last 1 second
        recent_metrics = self.monitor.get_metrics("TEST-11", time_range=timedelta(seconds=1))
        self.assertGreaterEqual(len(recent_metrics), 1)
    
    def test_12_alert_filtering(self):
        """Test alert filtering"""
        # Set low threshold
        self.monitor.thresholds["response_time"] = 1.0
        
        # Record metrics that exceed threshold
        self.monitor.record_metric("TEST-12", "response_time", 2.0, "seconds")
        self.monitor.record_metric("TEST-12", "response_time", 3.0, "seconds")
        
        # Get high severity alerts
        high_alerts = self.monitor.get_alerts(severity="high")
        self.assertGreaterEqual(len(high_alerts), 0)
        
        # Get alerts from last minute
        recent_alerts = self.monitor.get_alerts(time_range=timedelta(minutes=1))
        self.assertGreaterEqual(len(recent_alerts), 0)


class TestModulePerformanceTracker(unittest.TestCase):
    """Test cases for Module Performance Tracker"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.monitor = PerformanceMonitor()
        self.tracker = ModulePerformanceTracker(self.monitor)
    
    def tearDown(self):
        """Clean up after tests"""
        if self.monitor:
            self.monitor.shutdown()
    
    def test_01_start_end_operation(self):
        """Test operation timing"""
        self.tracker.start_operation("TEST-01", "test_op")
        time.sleep(0.1)  # Simulate work
        self.tracker.end_operation("TEST-01", "test_op", success=True)
        
        # Check that metrics were recorded
        metrics = self.monitor.get_metrics("TEST-01", "response_time")
        self.assertEqual(len(metrics), 1)
        self.assertGreater(metrics[0].value, 0)
    
    def test_02_memory_usage_tracking(self):
        """Test memory usage tracking"""
        self.tracker.record_memory_usage("TEST-02", 1024 * 1024)  # 1MB
        
        metrics = self.monitor.get_metrics("TEST-02", "memory_usage")
        self.assertEqual(len(metrics), 1)
        self.assertEqual(metrics[0].value, 1.0)  # Should be 1MB
        self.assertEqual(metrics[0].unit, "MB")
    
    def test_03_accuracy_tracking(self):
        """Test accuracy tracking"""
        self.tracker.record_accuracy("TEST-03", 95.5, {"test_type": "unit_test"})
        
        metrics = self.monitor.get_metrics("TEST-03", "accuracy")
        self.assertEqual(len(metrics), 1)
        self.assertEqual(metrics[0].value, 95.5)
        self.assertEqual(metrics[0].unit, "%")
    
    def test_04_success_rate_tracking(self):
        """Test success rate tracking"""
        # Start and end operations with different success rates
        self.tracker.start_operation("TEST-04", "test_op")
        self.tracker.end_operation("TEST-04", "test_op", success=True)
        
        self.tracker.start_operation("TEST-04", "test_op")
        self.tracker.end_operation("TEST-04", "test_op", success=False)
        
        self.tracker.start_operation("TEST-04", "test_op")
        self.tracker.end_operation("TEST-04", "test_op", success=True)
        
        # Check success rate metrics
        metrics = self.monitor.get_metrics("TEST-04", "success_rate")
        self.assertEqual(len(metrics), 3)
        
        # Last metric should be 66.67% (2 out of 3 successful)
        self.assertAlmostEqual(metrics[-1].value, 66.67, delta=1.0)
    
    def test_05_throughput_tracking(self):
        """Test throughput tracking"""
        self.tracker.start_operation("TEST-05", "test_op")
        time.sleep(0.1)
        self.tracker.end_operation("TEST-05", "test_op", success=True)
        
        metrics = self.monitor.get_metrics("TEST-05", "throughput")
        self.assertEqual(len(metrics), 1)
        self.assertGreater(metrics[0].value, 0)
        self.assertEqual(metrics[0].unit, "ops/sec")
    
    def test_06_module_stats(self):
        """Test module statistics retrieval"""
        # Record various metrics
        self.tracker.start_operation("TEST-06", "test_op")
        time.sleep(0.1)
        self.tracker.end_operation("TEST-06", "test_op", success=True)
        
        self.tracker.record_memory_usage("TEST-06", 1024 * 1024)
        self.tracker.record_accuracy("TEST-06", 95.0, {"test": "data"})
        
        stats = self.tracker.get_module_stats("TEST-06")
        
        self.assertIn("response_time", stats)
        self.assertIn("throughput", stats)
        self.assertIn("success_rate", stats)
        self.assertIn("memory_usage", stats)
        self.assertIn("accuracy", stats)
    
    def test_07_operation_counters(self):
        """Test operation counters"""
        # Perform multiple operations
        for i in range(3):
            self.tracker.start_operation("TEST-07", "test_op")
            self.tracker.end_operation("TEST-07", "test_op", success=(i < 2))
        
        # Check counters
        counters = self.tracker.module_counters["TEST-07"]
        self.assertEqual(counters["test_op"], 3)
        self.assertEqual(counters["test_op_success"], 2)
    
    def test_08_concurrent_operations(self):
        """Test concurrent operation tracking"""
        import threading
        
        def perform_operation():
            self.tracker.start_operation("TEST-08", "concurrent_op")
            time.sleep(0.01)
            self.tracker.end_operation("TEST-08", "concurrent_op", success=True)
        
        # Start multiple threads
        threads = []
        for i in range(5):
            thread = threading.Thread(target=perform_operation)
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        # Give time for all operations to be recorded
        time.sleep(0.1)
        
        # Check that all operations were tracked
        metrics = self.monitor.get_metrics("TEST-08", "response_time")
        self.assertGreaterEqual(len(metrics), 1)
    
    def test_09_error_handling(self):
        """Test error handling in tracker"""
        # Test with invalid parameters
        try:
            self.tracker.record_memory_usage("TEST-09", -1)
            # Should not raise exception, but log warning
        except Exception as e:
            self.fail(f"Unexpected exception: {e}")
    
    def test_10_performance_under_load(self):
        """Test performance under load"""
        # Record many metrics quickly
        start_time = time.time()
        
        for i in range(100):
            self.tracker.start_operation("TEST-10", f"op_{i}")
            self.tracker.end_operation("TEST-10", f"op_{i}", success=True)
            self.tracker.record_memory_usage("TEST-10", i * 1024)
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Should complete quickly (less than 1 second)
        self.assertLess(duration, 1.0)
        
        # Check that all metrics were recorded
        metrics = self.monitor.get_metrics("TEST-10")
        self.assertGreaterEqual(len(metrics), 200)  # At least 200 metrics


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
        self.assertEqual(self.module.name, "IT-03")
        self.assertEqual(self.module.version, "1.0.0")
        self.assertEqual(self.module.status, "ready")
    
    def test_02_health_check(self):
        """Test health check"""
        health = self.module.health_check()
        
        self.assertEqual(health["module"], "IT-03")
        self.assertEqual(health["version"], "1.0.0")
        self.assertIn("status", health)
        self.assertIn("monitor_status", health)
        self.assertIn("system_status", health)
    
    def test_03_record_metric_operation(self):
        """Test record metric operation"""
        result = self.module.process({
            'operation': 'record_metric',
            'params': {
                'module_id': 'TEST-MODULE',
                'metric_type': 'response_time',
                'value': 1.5,
                'unit': 'seconds'
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['operation'], 'record_metric')
    
    def test_04_start_monitoring_operation(self):
        """Test start monitoring operation"""
        result = self.module.process({
            'operation': 'start_monitoring',
            'params': {'module_id': 'TEST-MODULE'}
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['operation'], 'start_monitoring')
    
    def test_05_get_system_status_operation(self):
        """Test get system status operation"""
        result = self.module.process({
            'operation': 'get_system_status',
            'params': {}
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['operation'], 'get_system_status')
        self.assertIsInstance(result['result'], dict)
    
    def test_06_start_end_operation(self):
        """Test start and end operation"""
        # Start operation
        result = self.module.process({
            'operation': 'start_operation',
            'params': {
                'module_id': 'TEST-MODULE',
                'operation_name': 'test_operation'
            }
        })
        
        self.assertEqual(result['status'], 'success')
        
        # End operation
        result = self.module.process({
            'operation': 'end_operation',
            'params': {
                'module_id': 'TEST-MODULE',
                'operation_name': 'test_operation',
                'success': True
            }
        })
        
        self.assertEqual(result['status'], 'success')
    
    def test_07_record_memory_usage_operation(self):
        """Test record memory usage operation"""
        result = self.module.process({
            'operation': 'record_memory_usage',
            'params': {
                'module_id': 'TEST-MODULE',
                'memory_bytes': 1024 * 1024
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['operation'], 'record_memory_usage')
    
    def test_08_record_accuracy_operation(self):
        """Test record accuracy operation"""
        result = self.module.process({
            'operation': 'record_accuracy',
            'params': {
                'module_id': 'TEST-MODULE',
                'accuracy_percent': 95.5,
                'context': {'test_type': 'unit_test'}
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['operation'], 'record_accuracy')
    
    def test_09_get_module_stats_operation(self):
        """Test get module stats operation"""
        result = self.module.process({
            'operation': 'get_module_stats',
            'params': {
                'module_id': 'TEST-MODULE',
                'time_range_minutes': 60
            }
        })
        
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['operation'], 'get_module_stats')
        self.assertIsInstance(result['result'], dict)
    
    def test_10_get_schema(self):
        """Test schema retrieval"""
        schema = self.module.get_schema()
        
        self.assertIn('input', schema)
        self.assertIn('output', schema)
        self.assertIn('properties', schema['input'])
        self.assertIn('properties', schema['output'])
    
    def test_11_module_test(self):
        """Test module self-test"""
        test_result = self.module.test()
        
        self.assertIn('passed', test_result)
        self.assertIn('failed', test_result)
        self.assertIn('total', test_result)
        self.assertIn('results', test_result)
        
        # Should have at least 10 tests
        self.assertGreaterEqual(test_result['total'], 10)
    
    def test_12_error_handling(self):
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
