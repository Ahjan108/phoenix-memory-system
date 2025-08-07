#!/usr/bin/env python3
"""
EN-01 Module - Standard Interface Implementation
Phoenix Memory System - Prompt Tracker
"""

import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from en_01 import PromptTracker, generate_test_data

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Module:
    """Standard interface for EN-01 Prompt Tracker Module"""
    
    def __init__(self, config_path=None):
        """Initialize module with optional config"""
        self.name = "EN-01"
        self.version = "1.0.0"
        self.status = "initialized"
        self.prompt_tracker = None
        self.config = self._load_config(config_path) if config_path else {}
        
        # Initialize prompt tracker
        db_path = self.config.get('db_path', 'prompt_tracker.db')
        
        try:
            self.prompt_tracker = PromptTracker(db_path=db_path)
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
            if self.prompt_tracker:
                # Test database connection
                stats = self.prompt_tracker.get_prompt_stats()
                return {
                    "status": "healthy",
                    "module": self.name,
                    "version": self.version,
                    "database_status": "connected",
                    "prompt_stats": stats
                }
            else:
                return {
                    "status": "unhealthy",
                    "module": self.name,
                    "version": self.version,
                    "error": "Prompt tracker not initialized"
                }
        except Exception as e:
            return {
                "status": "unhealthy",
                "module": self.name,
                "version": self.version,
                "error": str(e)
            }
    
    def process(self, input_data):
        """Main processing function - Prompt tracking operations"""
        try:
            operation = input_data.get('operation')
            params = input_data.get('params', {})
            
            if operation == 'create_prompt':
                result = self.prompt_tracker.create_prompt(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'get_prompt':
                result = self.prompt_tracker.get_prompt(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'update_prompt':
                result = self.prompt_tracker.update_prompt(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'record_outcome':
                result = self.prompt_tracker.record_outcome(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'get_outcomes':
                result = self.prompt_tracker.get_outcomes(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'create_prompt_version':
                result = self.prompt_tracker.create_prompt_version(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'get_prompt_versions':
                result = self.prompt_tracker.get_prompt_versions(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'record_analytics':
                result = self.prompt_tracker.record_analytics(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'get_analytics':
                result = self.prompt_tracker.get_analytics(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'search_prompts':
                result = self.prompt_tracker.search_prompts(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'get_prompt_stats':
                result = self.prompt_tracker.get_prompt_stats()
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'generate_test_data':
                num_prompts = params.get('num_prompts', 50)
                generate_test_data(self.prompt_tracker, num_prompts)
                return {"result": f"Generated {num_prompts} test prompts", "status": "success", "operation": operation}
            
            else:
                return {
                    "result": None,
                    "status": "error",
                    "error": f"Unknown operation: {operation}",
                    "available_operations": [
                        'create_prompt', 'get_prompt', 'update_prompt', 'record_outcome',
                        'get_outcomes', 'create_prompt_version', 'get_prompt_versions',
                        'record_analytics', 'get_analytics', 'search_prompts', 'get_prompt_stats',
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
                        "description": "Prompt tracking operation to perform",
                        "enum": [
                            "create_prompt", "get_prompt", "update_prompt", "record_outcome",
                            "get_outcomes", "create_prompt_version", "get_prompt_versions",
                            "record_analytics", "get_analytics", "search_prompts", "get_prompt_stats",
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
            
            # Test 2: Create prompt
            try:
                result = self.process({
                    'operation': 'create_prompt',
                    'params': {
                        'prompt_text': 'Test prompt for testing',
                        'prompt_type': 'test',
                        'prompt_version': '1.0',
                        'metadata': {'test': True},
                        'tags': 'test,example',
                        'source': 'test_suite'
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Create prompt: PASS")
                    prompt_id = result['result']
                else:
                    failed += 1
                    test_results.append(f"Create prompt: FAIL - {result.get('error', 'Unknown error')}")
                    prompt_id = None
            except Exception as e:
                failed += 1
                test_results.append(f"Create prompt: FAIL - {e}")
                prompt_id = None
            
            # Test 3: Get prompt
            if prompt_id:
                try:
                    result = self.process({
                        'operation': 'get_prompt',
                        'params': {'prompt_id': prompt_id}
                    })
                    if result['status'] == 'success':
                        passed += 1
                        test_results.append("Get prompt: PASS")
                    else:
                        failed += 1
                        test_results.append(f"Get prompt: FAIL - {result.get('error', 'Unknown error')}")
                except Exception as e:
                    failed += 1
                    test_results.append(f"Get prompt: FAIL - {e}")
            
            # Test 4: Record outcome
            if prompt_id:
                try:
                    result = self.process({
                        'operation': 'record_outcome',
                        'params': {
                            'prompt_id': prompt_id,
                            'outcome_text': 'Test outcome for testing',
                            'outcome_type': 'response',
                            'success_score': 0.8,
                            'quality_score': 0.7,
                            'response_time': 1.5,
                            'metadata': {'test': True},
                            'feedback': 'Test feedback'
                        }
                    })
                    if result['status'] == 'success':
                        passed += 1
                        test_results.append("Record outcome: PASS")
                    else:
                        failed += 1
                        test_results.append(f"Record outcome: FAIL - {result.get('error', 'Unknown error')}")
                except Exception as e:
                    failed += 1
                    test_results.append(f"Record outcome: FAIL - {e}")
            
            # Test 5: Get outcomes
            if prompt_id:
                try:
                    result = self.process({
                        'operation': 'get_outcomes',
                        'params': {'prompt_id': prompt_id, 'limit': 10}
                    })
                    if result['status'] == 'success':
                        passed += 1
                        test_results.append("Get outcomes: PASS")
                    else:
                        failed += 1
                        test_results.append(f"Get outcomes: FAIL - {result.get('error', 'Unknown error')}")
                except Exception as e:
                    failed += 1
                    test_results.append(f"Get outcomes: FAIL - {e}")
            
            # Test 6: Search prompts
            try:
                result = self.process({
                    'operation': 'search_prompts',
                    'params': {'query': 'test', 'limit': 10}
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Search prompts: PASS")
                else:
                    failed += 1
                    test_results.append(f"Search prompts: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Search prompts: FAIL - {e}")
            
            # Test 7: Get prompt stats
            try:
                result = self.process({
                    'operation': 'get_prompt_stats'
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Get prompt stats: PASS")
                else:
                    failed += 1
                    test_results.append(f"Get prompt stats: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Get prompt stats: FAIL - {e}")
            
            # Test 8: Record analytics
            if prompt_id:
                try:
                    result = self.process({
                        'operation': 'record_analytics',
                        'params': {
                            'prompt_id': prompt_id,
                            'metric_name': 'test_metric',
                            'metric_value': 0.85,
                            'metric_unit': 'score',
                            'metadata': {'test': True}
                        }
                    })
                    if result['status'] == 'success':
                        passed += 1
                        test_results.append("Record analytics: PASS")
                    else:
                        failed += 1
                        test_results.append(f"Record analytics: FAIL - {result.get('error', 'Unknown error')}")
                except Exception as e:
                    failed += 1
                    test_results.append(f"Record analytics: FAIL - {e}")
            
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
        if self.prompt_tracker:
            self.prompt_tracker.close()
            logger.info(f"Module {self.name} closed")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
