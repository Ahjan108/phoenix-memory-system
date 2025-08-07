#!/usr/bin/env python3
"""
AI-09 Module - Standard Interface Implementation
Phoenix Memory System - Regression Guard
"""

import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from ai_09 import RegressionGuard

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Module:
    """Standard interface for AI-09 Regression Guard Module"""

    def __init__(self, config_path=None):
        """Initialize module with optional config"""
        self.name = "AI-09"
        self.version = "1.0.0"
        self.status = "initialized"
        self.regression_guard = None
        self.config = self._load_config(config_path) if config_path else {}

        # Initialize regression guard
        try:
            self.regression_guard = RegressionGuard(self.config)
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
            if self.regression_guard and self.status == "ready":
                return {
                    "status": "healthy",
                    "module": self.name,
                    "version": self.version,
                    "regression_guard_status": "ready"
                }
            else:
                return {
                    "status": "unhealthy",
                    "module": self.name,
                    "version": self.version,
                    "error": "Regression guard not initialized"
                }
        except Exception as e:
            return {
                "status": "unhealthy",
                "module": self.name,
                "version": self.version,
                "error": str(e)
            }

    def process(self, input_data):
        """Main processing function - Regression detection operations"""
        try:
            operation = input_data.get('operation')
            params = input_data.get('params', {})

            if operation == 'detect_regression':
                data = params.get('data', [])
                threshold = params.get('threshold', None)
                result = self.regression_guard.detect_regression(data, threshold)
                return {"result": result, "status": "success", "operation": operation}

            elif operation == 'analyze_quality_trends':
                data = params.get('data', [])
                time_window = params.get('time_window', '7d')
                result = self.regression_guard.analyze_quality_trends(data, time_window)
                return {"result": result, "status": "success", "operation": operation}

            elif operation == 'get_regression_alerts':
                severity_filter = params.get('severity_filter', None)
                result = self.regression_guard.get_regression_alerts(severity_filter)
                return {"result": result, "status": "success", "operation": operation}

            elif operation == 'validate_regression':
                regression_id = params.get('regression_id', '')
                validation_data = params.get('validation_data', {})
                result = self.regression_guard.validate_regression(regression_id, validation_data)
                return {"result": result, "status": "success", "operation": operation}

            else:
                return {
                    "result": None,
                    "status": "error",
                    "error": f"Unknown operation: {operation}",
                    "available_operations": [
                        'detect_regression', 'analyze_quality_trends',
                        'get_regression_alerts', 'validate_regression'
                    ]
                }

        except Exception as e:
            logger.error(f"Process operation failed: {e}")
            return {
                "result": None,
                "status": "error",
                "error": str(e)
            }

    def _process_internal(self, data):
        """Internal processing logic"""
        if self.regression_guard:
            return self.regression_guard.process_data(data)
        return {"status": "error", "error": "Regression guard not initialized"}
        pass

    def get_schema(self):
        """Return input/output schema"""
        return {
            "input": {
                "type": "object",
                "properties": {
                    "operation": {
                        "type": "string",
                        "description": "Regression detection operation to perform",
                        "enum": [
                            "detect_quality_regression", "analyze_memory_quality",
                            "track_performance_metrics", "get_health_status",
                            "generate_test_data"
                        ]
                    },
                    "params": {
                        "type": "object",
                        "description": "Parameters for the operation"
                    }
                },
                "required": ["operation"]
            },
            "output": {
                "type": "object",
                "properties": {
                    "result": {
                        "type": "any",
                        "description": "Operation result"
                    },
                    "status": {
                        "type": "string",
                        "enum": ["success", "error"]
                    },
                    "operation": {
                        "type": "string",
                        "description": "Operation that was performed"
                    },
                    "error": {
                        "type": "string",
                        "description": "Error message if status is error"
                    }
                }
            }
        }

    def test(self):
        """Run self-tests"""
        passed = 0
        failed = 0
        test_results = []

        try:
            # Test 1: Health check
            health = self.health_check()
            if health['status'] == 'healthy':
                passed += 1
                test_results.append("Health check: PASS")
            else:
                failed += 1
                test_results.append(f"Health check: FAIL - {health.get('error', 'Unknown error')}")

            # Test 2: Generate test data
            try:
                result = self.process({
                    'operation': 'generate_test_data',
                    'params': {'num_metrics': 10, 'num_memory_items': 20}
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Generate test data: PASS")
                else:
                    failed += 1
                    test_results.append(f"Generate test data: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Generate test data: FAIL - {e}")

            # Test 3: Analyze memory quality
            try:
                test_items = generate_test_memory_items(10)
                result = self.process({
                    'operation': 'analyze_memory_quality',
                    'params': {'memory_items': test_items}
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Analyze memory quality: PASS")
                else:
                    failed += 1
                    test_results.append(f"Analyze memory quality: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Analyze memory quality: FAIL - {e}")

            # Test 4: Detect quality regression
            try:
                test_metrics = generate_test_metrics(20)
                current_metrics = test_metrics[-1]
                historical_metrics = test_metrics[:-1]
                
                result = self.process({
                    'operation': 'detect_quality_regression',
                    'params': {
                        'current_metrics': current_metrics,
                        'historical_metrics': historical_metrics
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Detect quality regression: PASS")
                else:
                    failed += 1
                    test_results.append(f"Detect quality regression: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Detect quality regression: FAIL - {e}")

            # Test 5: Track performance metrics
            try:
                result = self.process({
                    'operation': 'track_performance_metrics',
                    'params': {
                        'metrics': {'accuracy': 0.95, 'response_time': 0.1},
                        'category': 'test'
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Track performance metrics: PASS")
                else:
                    failed += 1
                    test_results.append(f"Track performance metrics: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Track performance metrics: FAIL - {e}")

            # Test 6: Get health status
            try:
                result = self.process({
                    'operation': 'get_health_status'
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Get health status: PASS")
                else:
                    failed += 1
                    test_results.append(f"Get health status: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Get health status: FAIL - {e}")

            # Test 7: Test with insufficient data
            try:
                result = self.process({
                    'operation': 'detect_quality_regression',
                    'params': {
                        'current_metrics': {'accuracy': 0.9},
                        'historical_metrics': []  # Empty historical data
                    }
                })
                if result['status'] == 'success' and not result['result']['regression_detected']:
                    passed += 1
                    test_results.append("Insufficient data handling: PASS")
                else:
                    failed += 1
                    test_results.append("Insufficient data handling: FAIL")
            except Exception as e:
                failed += 1
                test_results.append(f"Insufficient data handling: FAIL - {e}")

            # Test 8: Test with empty memory items
            try:
                result = self.process({
                    'operation': 'analyze_memory_quality',
                    'params': {'memory_items': []}
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Empty memory items handling: PASS")
                else:
                    failed += 1
                    test_results.append(f"Empty memory items handling: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Empty memory items handling: FAIL - {e}")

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
        """Close module resources"""
        try:
            if self.regression_guard:
                self.regression_guard.cleanup()
            self.status = "closed"
            logger.info(f"Module {self.name} closed successfully")
        except Exception as e:
            logger.error(f"Error closing module {self.name}: {e}")
            self.status = "closed"  # Still mark as closed even if cleanup fails

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
