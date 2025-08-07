#!/usr/bin/env python3
"""
IT-03 Module - Standard Interface Implementation
Phoenix Memory System - Performance Monitor
"""

import json
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from it_03 import PerformanceMonitor, ModulePerformanceTracker, generate_test_data

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Module:
    """Standard interface for IT-03 Performance Monitor Module"""
    
    def __init__(self, config_path=None):
        """Initialize module with optional config"""
        self.name = "IT-03"
        self.version = "1.0.0"
        self.status = "initialized"
        self.monitor = None
        self.tracker = None
        self.config = self._load_config(config_path) if config_path else {}
        
        try:
            self.monitor = PerformanceMonitor(config=self.config)
            self.tracker = ModulePerformanceTracker(self.monitor)
            self.status = "ready"
            logger.info(f"Module {self.name} initialized successfully")
        except Exception as e:
            self.status = "error"
            logger.error(f"Module {self.name} initialization failed: {e}")
            raise
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from file"""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Failed to load config from {config_path}: {e}")
            return {}
    
    def health_check(self):
        """Return module health status"""
        try:
            if self.monitor:
                monitor_health = self.monitor.health_check()
                system_status = self.monitor.get_system_status()
                return {
                    "status": "healthy",
                    "module": self.name,
                    "version": self.version,
                    "monitor_status": monitor_health,
                    "system_status": system_status
                }
            else:
                return {
                    "status": "unhealthy",
                    "module": self.name,
                    "version": self.version,
                    "error": "Performance monitor not initialized"
                }
        except Exception as e:
            return {
                "status": "unhealthy",
                "module": self.name,
                "version": self.version,
                "error": str(e)
            }
    
    def process(self, input_data):
        """Main processing function - Performance Monitor operations"""
        try:
            operation = input_data.get('operation')
            params = input_data.get('params', {})
            
            if operation == 'record_metric':
                module_id = params.get('module_id')
                metric_type = params.get('metric_type')
                value = params.get('value')
                unit = params.get('unit', '')
                context = params.get('context', {})
                
                self.monitor.record_metric(module_id, metric_type, value, unit, context)
                return {"result": "metric_recorded", "status": "success", "operation": operation}
            
            elif operation == 'start_monitoring':
                module_id = params.get('module_id')
                self.monitor.monitor_module(module_id)
                return {"result": "monitoring_started", "status": "success", "operation": operation}
            
            elif operation == 'stop_monitoring':
                module_id = params.get('module_id')
                self.monitor.stop_monitoring(module_id)
                return {"result": "monitoring_stopped", "status": "success", "operation": operation}
            
            elif operation == 'get_metrics':
                module_id = params.get('module_id')
                metric_type = params.get('metric_type')
                time_range_minutes = params.get('time_range_minutes')
                
                time_range = timedelta(minutes=time_range_minutes) if time_range_minutes else None
                metrics = self.monitor.get_metrics(module_id, metric_type, time_range)
                
                return {
                    "result": [metric.to_dict() for metric in metrics],
                    "status": "success",
                    "operation": operation,
                    "count": len(metrics)
                }
            
            elif operation == 'get_statistics':
                module_id = params.get('module_id')
                metric_type = params.get('metric_type')
                time_range_minutes = params.get('time_range_minutes')
                
                time_range = timedelta(minutes=time_range_minutes) if time_range_minutes else None
                stats = self.monitor.get_statistics(module_id, metric_type, time_range)
                
                return {"result": stats, "status": "success", "operation": operation}
            
            elif operation == 'get_alerts':
                severity = params.get('severity')
                time_range_minutes = params.get('time_range_minutes')
                
                time_range = timedelta(minutes=time_range_minutes) if time_range_minutes else None
                alerts = self.monitor.get_alerts(severity, time_range)
                
                return {
                    "result": alerts,
                    "status": "success",
                    "operation": operation,
                    "count": len(alerts)
                }
            
            elif operation == 'get_system_status':
                status = self.monitor.get_system_status()
                return {"result": status, "status": "success", "operation": operation}
            
            elif operation == 'start_operation':
                module_id = params.get('module_id')
                operation_name = params.get('operation_name')
                
                self.tracker.start_operation(module_id, operation_name)
                return {"result": "operation_started", "status": "success", "operation": operation}
            
            elif operation == 'end_operation':
                module_id = params.get('module_id')
                operation_name = params.get('operation_name')
                success = params.get('success', True)
                
                self.tracker.end_operation(module_id, operation_name, success)
                return {"result": "operation_ended", "status": "success", "operation": operation}
            
            elif operation == 'record_memory_usage':
                module_id = params.get('module_id')
                memory_bytes = params.get('memory_bytes')
                
                self.tracker.record_memory_usage(module_id, memory_bytes)
                return {"result": "memory_recorded", "status": "success", "operation": operation}
            
            elif operation == 'record_accuracy':
                module_id = params.get('module_id')
                accuracy_percent = params.get('accuracy_percent')
                context = params.get('context', {})
                
                self.tracker.record_accuracy(module_id, accuracy_percent, context)
                return {"result": "accuracy_recorded", "status": "success", "operation": operation}
            
            elif operation == 'get_module_stats':
                module_id = params.get('module_id')
                time_range_minutes = params.get('time_range_minutes')
                
                time_range = timedelta(minutes=time_range_minutes) if time_range_minutes else None
                stats = self.tracker.get_module_stats(module_id, time_range)
                
                return {"result": stats, "status": "success", "operation": operation}
            
            else:
                return {"result": None, "status": "error", "error": f"Unknown operation: {operation}"}
                
        except Exception as e:
            logger.error(f"Error in process: {e}")
            return {"result": None, "status": "error", "error": str(e)}
    
    def get_schema(self):
        """Return input/output schema"""
        return {
            "input": {
                "type": "object",
                "properties": {
                    "operation": {"type": "string", "enum": [
                        "record_metric", "start_monitoring", "stop_monitoring", "get_metrics",
                        "get_statistics", "get_alerts", "get_system_status", "start_operation",
                        "end_operation", "record_memory_usage", "record_accuracy", "get_module_stats"
                    ]},
                    "params": {"type": "object"}
                }
            },
            "output": {
                "type": "object",
                "properties": {
                    "result": {"type": "object"},
                    "status": {"type": "string"},
                    "error": {"type": "string"}
                }
            }
        }
    
    def test(self):
        """Run self-tests"""
        passed = 0
        failed = 0
        test_results = []
        
        try:
            # Test 1: Module initialization
            try:
                test_module = Module()
                passed += 1
                test_results.append("Module initialization: PASS")
            except Exception as e:
                failed += 1
                test_results.append(f"Module initialization: FAIL - {e}")
            
            # Test 2: Health check
            try:
                result = self.health_check()
                if result['status'] == 'healthy':
                    passed += 1
                    test_results.append("Health check: PASS")
                else:
                    failed += 1
                    test_results.append(f"Health check: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Health check: FAIL - {e}")
            
            # Test 3: Record metric
            try:
                result = self.process({
                    'operation': 'record_metric',
                    'params': {
                        'module_id': 'TEST-01',
                        'metric_type': 'response_time',
                        'value': 1.5,
                        'unit': 'seconds'
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Record metric: PASS")
                else:
                    failed += 1
                    test_results.append(f"Record metric: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Record metric: FAIL - {e}")
            
            # Test 4: Start monitoring
            try:
                result = self.process({
                    'operation': 'start_monitoring',
                    'params': {'module_id': 'TEST-01'}
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Start monitoring: PASS")
                else:
                    failed += 1
                    test_results.append(f"Start monitoring: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Start monitoring: FAIL - {e}")
            
            # Test 5: Get system status
            try:
                result = self.process({
                    'operation': 'get_system_status',
                    'params': {}
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Get system status: PASS")
                else:
                    failed += 1
                    test_results.append(f"Get system status: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Get system status: FAIL - {e}")
            
            # Test 6: Start operation
            try:
                result = self.process({
                    'operation': 'start_operation',
                    'params': {
                        'module_id': 'TEST-01',
                        'operation_name': 'test_operation'
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Start operation: PASS")
                else:
                    failed += 1
                    test_results.append(f"Start operation: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Start operation: FAIL - {e}")
            
            # Test 7: End operation
            try:
                result = self.process({
                    'operation': 'end_operation',
                    'params': {
                        'module_id': 'TEST-01',
                        'operation_name': 'test_operation',
                        'success': True
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("End operation: PASS")
                else:
                    failed += 1
                    test_results.append(f"End operation: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"End operation: FAIL - {e}")
            
            # Test 8: Record memory usage
            try:
                result = self.process({
                    'operation': 'record_memory_usage',
                    'params': {
                        'module_id': 'TEST-01',
                        'memory_bytes': 1024 * 1024  # 1MB
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Record memory usage: PASS")
                else:
                    failed += 1
                    test_results.append(f"Record memory usage: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Record memory usage: FAIL - {e}")
            
            # Test 9: Record accuracy
            try:
                result = self.process({
                    'operation': 'record_accuracy',
                    'params': {
                        'module_id': 'TEST-01',
                        'accuracy_percent': 95.5,
                        'context': {'test_type': 'unit_test'}
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Record accuracy: PASS")
                else:
                    failed += 1
                    test_results.append(f"Record accuracy: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Record accuracy: FAIL - {e}")
            
            # Test 10: Get module stats
            try:
                result = self.process({
                    'operation': 'get_module_stats',
                    'params': {
                        'module_id': 'TEST-01',
                        'time_range_minutes': 60
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Get module stats: PASS")
                else:
                    failed += 1
                    test_results.append(f"Get module stats: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Get module stats: FAIL - {e}")
            
            # Test 11: Get metrics
            try:
                result = self.process({
                    'operation': 'get_metrics',
                    'params': {
                        'module_id': 'TEST-01',
                        'time_range_minutes': 60
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Get metrics: PASS")
                else:
                    failed += 1
                    test_results.append(f"Get metrics: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Get metrics: FAIL - {e}")
            
            # Test 12: Get alerts
            try:
                result = self.process({
                    'operation': 'get_alerts',
                    'params': {
                        'time_range_minutes': 60
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Get alerts: PASS")
                else:
                    failed += 1
                    test_results.append(f"Get alerts: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Get alerts: FAIL - {e}")
            
        except Exception as e:
            failed += 1
            test_results.append(f"Test suite error: {e}")
        
        logger.info(f"Test results: {passed} passed, {failed} failed")
        for result in test_results:
            logger.info(f"  {result}")
        
        return {
            "passed": passed,
            "failed": failed,
            "total": passed + failed,
            "results": test_results
        }
    
    def close(self):
        """Close performance monitor"""
        if self.monitor:
            self.monitor.shutdown()
            logger.info(f"Module {self.name} closed")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
