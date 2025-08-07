#!/usr/bin/env python3
"""
IT-02 Module - Standard Interface Implementation
Phoenix Memory System - Test Generator
"""

import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List
from it_02 import TestDataGenerator, TestRecord, generate_test_data

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Module:
    """Standard interface for IT-02 Test Generator Module"""
    
    def __init__(self, config_path=None):
        """Initialize module with optional config"""
        self.name = "IT-02"
        self.version = "1.0.0"
        self.status = "initialized"
        self.generator = None
        self.config = self._load_config(config_path) if config_path else {}
        
        try:
            self.generator = TestDataGenerator(config=self.config)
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
            if self.generator:
                stats = self.generator.get_statistics()
                return {
                    "status": "healthy",
                    "module": self.name,
                    "version": self.version,
                    "available_types": stats["available_types"],
                    "generator_status": "ready"
                }
            else:
                return {
                    "status": "unhealthy",
                    "module": self.name,
                    "version": self.version,
                    "error": "Test generator not initialized"
                }
        except Exception as e:
            return {
                "status": "unhealthy",
                "module": self.name,
                "version": self.version,
                "error": str(e)
            }
    
    def process(self, input_data):
        """Main processing function - Test Generator operations"""
        try:
            operation = input_data.get('operation')
            params = input_data.get('params', {})
            
            if operation == 'generate_test_data':
                data_type = params.get('data_type')
                count = params.get('count', 1)
                
                records = self.generator.generate_test_data(data_type, count)
                return {
                    "result": [record.to_dict() for record in records],
                    "status": "success",
                    "operation": operation,
                    "count": len(records)
                }
            
            elif operation == 'generate_bulk_data':
                specifications = params.get('specifications', {})
                
                results = self.generator.generate_bulk_data(specifications)
                return {
                    "result": {
                        data_type: [record.to_dict() for record in records]
                        for data_type, records in results.items()
                    },
                    "status": "success",
                    "operation": operation,
                    "total_records": sum(len(records) for records in results.values())
                }
            
            elif operation == 'get_available_types':
                types = self.generator.get_available_types()
                return {
                    "result": types,
                    "status": "success",
                    "operation": operation,
                    "count": len(types)
                }
            
            elif operation == 'get_generator_stats':
                stats = self.generator.get_statistics()
                return {
                    "result": stats,
                    "status": "success",
                    "operation": operation
                }
            
            elif operation == 'generate_10k_records':
                # Generate 10,000 test records as specified in requirements
                specifications = {
                    'user_data': 1000,
                    'memory_items': 2000,
                    'rules': 500,
                    'conflicts': 300,
                    'patterns': 800,
                    'sessions': 1200,
                    'conversations': 600,
                    'code_snippets': 1500,
                    'documents': 800,
                    'analytics': 1300
                }
                
                results = self.generator.generate_bulk_data(specifications)
                total_records = sum(len(records) for records in results.values())
                
                return {
                    "result": {
                        data_type: [record.to_dict() for record in records]
                        for data_type, records in results.items()
                    },
                    "status": "success",
                    "operation": operation,
                    "total_records": total_records,
                    "target": 10000,
                    "achieved": total_records
                }
            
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
                        "generate_test_data", "generate_bulk_data", "get_available_types",
                        "get_generator_stats", "generate_10k_records"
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
            
            # Test 3: Get available types
            try:
                result = self.process({
                    'operation': 'get_available_types',
                    'params': {}
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Get available types: PASS")
                else:
                    failed += 1
                    test_results.append(f"Get available types: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Get available types: FAIL - {e}")
            
            # Test 4: Generate single test data
            try:
                result = self.process({
                    'operation': 'generate_test_data',
                    'params': {
                        'data_type': 'user_data',
                        'count': 1
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Generate single test data: PASS")
                else:
                    failed += 1
                    test_results.append(f"Generate single test data: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Generate single test data: FAIL - {e}")
            
            # Test 5: Generate bulk data
            try:
                result = self.process({
                    'operation': 'generate_bulk_data',
                    'params': {
                        'specifications': {
                            'user_data': 5,
                            'memory_items': 3,
                            'rules': 2
                        }
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Generate bulk data: PASS")
                else:
                    failed += 1
                    test_results.append(f"Generate bulk data: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Generate bulk data: FAIL - {e}")
            
            # Test 6: Generate 10k records
            try:
                result = self.process({
                    'operation': 'generate_10k_records',
                    'params': {}
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Generate 10k records: PASS")
                else:
                    failed += 1
                    test_results.append(f"Generate 10k records: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Generate 10k records: FAIL - {e}")
            
            # Test 7: Get generator stats
            try:
                result = self.process({
                    'operation': 'get_generator_stats',
                    'params': {}
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Get generator stats: PASS")
                else:
                    failed += 1
                    test_results.append(f"Get generator stats: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Get generator stats: FAIL - {e}")
            
            # Test 8: Generate all data types
            try:
                available_types = self.generator.get_available_types()
                for data_type in available_types[:3]:  # Test first 3 types
                    result = self.process({
                        'operation': 'generate_test_data',
                        'params': {
                            'data_type': data_type,
                            'count': 1
                        }
                    })
                    if result['status'] == 'success':
                        passed += 1
                        test_results.append(f"Generate {data_type}: PASS")
                    else:
                        failed += 1
                        test_results.append(f"Generate {data_type}: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Generate all data types: FAIL - {e}")
            
            # Test 9: Error handling for invalid data type
            try:
                result = self.process({
                    'operation': 'generate_test_data',
                    'params': {
                        'data_type': 'invalid_type',
                        'count': 1
                    }
                })
                if result['status'] == 'error':
                    passed += 1
                    test_results.append("Error handling for invalid type: PASS")
                else:
                    failed += 1
                    test_results.append("Error handling for invalid type: FAIL - Should have returned error")
            except Exception as e:
                failed += 1
                test_results.append(f"Error handling for invalid type: FAIL - {e}")
            
            # Test 10: Large count generation
            try:
                result = self.process({
                    'operation': 'generate_test_data',
                    'params': {
                        'data_type': 'user_data',
                        'count': 100
                    }
                })
                if result['status'] == 'success' and result.get('count', 0) == 100:
                    passed += 1
                    test_results.append("Large count generation: PASS")
                else:
                    failed += 1
                    test_results.append(f"Large count generation: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Large count generation: FAIL - {e}")
            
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
        """Close test generator"""
        logger.info(f"Module {self.name} closed")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
