#!/usr/bin/env python3
"""
DF-01 Module - Standard Interface Implementation
Phoenix Memory System - Core Database Schema
"""

import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from df_01 import DatabaseSchema, generate_test_data

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Module:
    """Standard interface for DF-01 Core Database Schema Module"""
    
    def __init__(self, config_path=None):
        """Initialize module with optional config"""
        self.name = "DF-01"
        self.version = "1.0.0"
        self.status = "initialized"
        self.db_schema = None
        self.config = self._load_config(config_path) if config_path else {}
        
        # Initialize database schema
        db_path = self.config.get('db_path', 'phoenix_memory.db')
        db_type = self.config.get('db_type', 'sqlite')
        
        try:
            self.db_schema = DatabaseSchema(db_path=db_path, db_type=db_type)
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
            if self.db_schema:
                # Test database connection
                stats = self.db_schema.get_database_stats()
                return {
                    "status": "healthy",
                    "module": self.name,
                    "version": self.version,
                    "database_status": "connected",
                    "database_stats": stats
                }
            else:
                return {
                    "status": "unhealthy",
                    "module": self.name,
                    "version": self.version,
                    "error": "Database schema not initialized"
                }
        except Exception as e:
            return {
                "status": "unhealthy",
                "module": self.name,
                "version": self.version,
                "error": str(e)
            }
    
    def process(self, input_data):
        """Main processing function - Database operations"""
        try:
            operation = input_data.get('operation')
            params = input_data.get('params', {})
            
            if operation == 'create_memory_item':
                result = self.db_schema.create_memory_item(**params)
                self.db_schema.connection.commit()
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'get_memory_item':
                result = self.db_schema.get_memory_item(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'update_memory_item':
                result = self.db_schema.update_memory_item(**params)
                self.db_schema.connection.commit()
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'delete_memory_item':
                result = self.db_schema.delete_memory_item(**params)
                self.db_schema.connection.commit()
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'search_memory_items':
                result = self.db_schema.search_memory_items(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'create_rule':
                result = self.db_schema.create_rule(**params)
                self.db_schema.connection.commit()
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'get_rules':
                result = self.db_schema.get_rules(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'create_session':
                result = self.db_schema.create_session(**params)
                self.db_schema.connection.commit()
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'end_session':
                result = self.db_schema.end_session(**params)
                self.db_schema.connection.commit()
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'get_stats':
                result = self.db_schema.get_database_stats()
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'generate_test_data':
                num_records = params.get('num_records', 1000)
                generate_test_data(self.db_schema, num_records)
                return {"result": f"Generated {num_records} test records", "status": "success", "operation": operation}
            
            else:
                return {
                    "result": None,
                    "status": "error",
                    "error": f"Unknown operation: {operation}",
                    "available_operations": [
                        'create_memory_item', 'get_memory_item', 'update_memory_item',
                        'delete_memory_item', 'search_memory_items', 'create_rule',
                        'get_rules', 'create_session', 'end_session', 'get_stats',
                        'generate_test_data'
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
        # This is handled by the process method above
        pass
    
    def get_schema(self):
        """Return input/output schema"""
        return {
            "input": {
                "type": "object",
                "properties": {
                    "operation": {
                        "type": "string",
                        "description": "Database operation to perform",
                        "enum": [
                            "create_memory_item", "get_memory_item", "update_memory_item",
                            "delete_memory_item", "search_memory_items", "create_rule",
                            "get_rules", "create_session", "end_session", "get_stats",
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
            
            # Test 2: Create memory item
            try:
                result = self.process({
                    'operation': 'create_memory_item',
                    'params': {
                        'content': 'Test memory item for testing',
                        'item_type': 'test',
                        'source': 'test_suite'
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Create memory item: PASS")
                else:
                    failed += 1
                    test_results.append(f"Create memory item: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Create memory item: FAIL - {e}")
            
            # Test 3: Get memory item
            try:
                result = self.process({
                    'operation': 'get_memory_item',
                    'params': {'item_id': 1}
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Get memory item: PASS")
                else:
                    failed += 1
                    test_results.append(f"Get memory item: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Get memory item: FAIL - {e}")
            
            # Test 4: Search memory items
            try:
                result = self.process({
                    'operation': 'search_memory_items',
                    'params': {'limit': 10}
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Search memory items: PASS")
                else:
                    failed += 1
                    test_results.append(f"Search memory items: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Search memory items: FAIL - {e}")
            
            # Test 5: Create rule
            try:
                result = self.process({
                    'operation': 'create_rule',
                    'params': {
                        'rule_text': 'Test rule for testing',
                        'category': 'test',
                        'priority': 1
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Create rule: PASS")
                else:
                    failed += 1
                    test_results.append(f"Create rule: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Create rule: FAIL - {e}")
            
            # Test 6: Get rules
            try:
                result = self.process({
                    'operation': 'get_rules',
                    'params': {'active_only': True}
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Get rules: PASS")
                else:
                    failed += 1
                    test_results.append(f"Get rules: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Get rules: FAIL - {e}")
            
            # Test 7: Create session
            try:
                result = self.process({
                    'operation': 'create_session',
                    'params': {'session_id': 'test_session_001'}
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Create session: PASS")
                else:
                    failed += 1
                    test_results.append(f"Create session: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Create session: FAIL - {e}")
            
            # Test 8: Get database stats
            try:
                result = self.process({
                    'operation': 'get_stats'
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Get database stats: PASS")
                else:
                    failed += 1
                    test_results.append(f"Get database stats: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Get database stats: FAIL - {e}")
            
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
        """Close database connection"""
        if self.db_schema:
            self.db_schema.close()
            logger.info(f"Module {self.name} closed")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
