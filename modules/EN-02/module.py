#!/usr/bin/env python3
"""
EN-02 Module - Standard Interface Implementation
Phoenix Memory System - Mirror Mode
"""

import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from en_02 import MirrorMode, generate_test_data

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Module:
    """Standard interface for EN-02 Mirror Mode Module"""
    
    def __init__(self, config_path=None):
        """Initialize module with optional config"""
        self.name = "EN-02"
        self.version = "1.0.0"
        self.status = "initialized"
        self.mirror_mode = None
        self.config = self._load_config(config_path) if config_path else {}
        
        # Initialize mirror mode
        db_path = self.config.get('db_path', 'mirror_mode.db')
        
        try:
            self.mirror_mode = MirrorMode(db_path=db_path)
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
            if self.mirror_mode:
                # Test database connection
                stats = self.mirror_mode.get_mirror_stats()
                return {
                    "status": "healthy",
                    "module": self.name,
                    "version": self.version,
                    "database_status": "connected",
                    "mirror_stats": stats
                }
            else:
                return {
                    "status": "unhealthy",
                    "module": self.name,
                    "version": self.version,
                    "error": "Mirror mode not initialized"
                }
        except Exception as e:
            return {
                "status": "unhealthy",
                "module": self.name,
                "version": self.version,
                "error": str(e)
            }
    
    def process(self, input_data):
        """Main processing function - Mirror mode operations"""
        try:
            operation = input_data.get('operation')
            params = input_data.get('params', {})
            
            if operation == 'create_user_profile':
                result = self.mirror_mode.create_user_profile(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'get_user_profile':
                result = self.mirror_mode.get_user_profile(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'update_user_profile':
                result = self.mirror_mode.update_user_profile(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'record_decision_pattern':
                result = self.mirror_mode.record_decision_pattern(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'get_decision_patterns':
                result = self.mirror_mode.get_decision_patterns(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'start_mirror_session':
                result = self.mirror_mode.start_mirror_session(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'end_mirror_session':
                result = self.mirror_mode.end_mirror_session(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'predict_decision':
                result = self.mirror_mode.predict_decision(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'record_prediction_result':
                result = self.mirror_mode.record_prediction_result(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'get_prediction_results':
                result = self.mirror_mode.get_prediction_results(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'get_mirror_stats':
                result = self.mirror_mode.get_mirror_stats()
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'generate_test_data':
                num_users = params.get('num_users', 10)
                generate_test_data(self.mirror_mode, num_users)
                return {"result": f"Generated {num_users} test users", "status": "success", "operation": operation}
            
            else:
                return {
                    "result": None,
                    "status": "error",
                    "error": f"Unknown operation: {operation}",
                    "available_operations": [
                        'create_user_profile', 'get_user_profile', 'update_user_profile',
                        'record_decision_pattern', 'get_decision_patterns', 'start_mirror_session',
                        'end_mirror_session', 'predict_decision', 'record_prediction_result',
                        'get_prediction_results', 'get_mirror_stats', 'generate_test_data'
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
                        "description": "Mirror mode operation to perform",
                        "enum": [
                            'create_user_profile', 'get_user_profile', 'update_user_profile',
                            'record_decision_pattern', 'get_decision_patterns', 'start_mirror_session',
                            'end_mirror_session', 'predict_decision', 'record_prediction_result',
                            'get_prediction_results', 'get_mirror_stats', 'generate_test_data'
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
            
            # Test 2: Create user profile
            try:
                result = self.process({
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
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Create user profile: PASS")
                else:
                    failed += 1
                    test_results.append(f"Create user profile: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Create user profile: FAIL - {e}")
            
            # Test 3: Get user profile
            try:
                result = self.process({
                    'operation': 'get_user_profile',
                    'params': {'user_id': 'test_user_001'}
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Get user profile: PASS")
                else:
                    failed += 1
                    test_results.append(f"Get user profile: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Get user profile: FAIL - {e}")
            
            # Test 4: Record decision pattern
            try:
                result = self.process({
                    'operation': 'record_decision_pattern',
                    'params': {
                        'user_id': 'test_user_001',
                        'decision_type': 'binary',
                        'decision_context': 'Test decision context',
                        'decision_outcome': 'yes',
                        'confidence_level': 0.8,
                        'response_time': 2.5,
                        'metadata': {'test': True}
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Record decision pattern: PASS")
                else:
                    failed += 1
                    test_results.append(f"Record decision pattern: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Record decision pattern: FAIL - {e}")
            
            # Test 5: Start mirror session
            try:
                result = self.process({
                    'operation': 'start_mirror_session',
                    'params': {
                        'user_id': 'test_user_001',
                        'session_type': 'prediction',
                        'metadata': {'test': True}
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Start mirror session: PASS")
                    session_id = result['result']
                else:
                    failed += 1
                    test_results.append(f"Start mirror session: FAIL - {result.get('error', 'Unknown error')}")
                    session_id = None
            except Exception as e:
                failed += 1
                test_results.append(f"Start mirror session: FAIL - {e}")
                session_id = None
            
            # Test 6: Predict decision
            try:
                result = self.process({
                    'operation': 'predict_decision',
                    'params': {
                        'user_id': 'test_user_001',
                        'decision_context': 'Should I proceed with the project?',
                        'decision_type': 'binary'
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Predict decision: PASS")
                else:
                    failed += 1
                    test_results.append(f"Predict decision: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Predict decision: FAIL - {e}")
            
            # Test 7: Get decision patterns
            try:
                result = self.process({
                    'operation': 'get_decision_patterns',
                    'params': {'user_id': 'test_user_001', 'limit': 10}
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Get decision patterns: PASS")
                else:
                    failed += 1
                    test_results.append(f"Get decision patterns: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Get decision patterns: FAIL - {e}")
            
            # Test 8: Get mirror stats
            try:
                result = self.process({
                    'operation': 'get_mirror_stats'
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Get mirror stats: PASS")
                else:
                    failed += 1
                    test_results.append(f"Get mirror stats: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Get mirror stats: FAIL - {e}")
            
            # Test 9: End mirror session (if session was created)
            if session_id:
                try:
                    result = self.process({
                        'operation': 'end_mirror_session',
                        'params': {
                            'session_id': session_id,
                            'success_score': 0.8,
                            'prediction_accuracy': 0.75,
                            'metadata': {'test': True}
                        }
                    })
                    if result['status'] == 'success':
                        passed += 1
                        test_results.append("End mirror session: PASS")
                    else:
                        failed += 1
                        test_results.append(f"End mirror session: FAIL - {result.get('error', 'Unknown error')}")
                except Exception as e:
                    failed += 1
                    test_results.append(f"End mirror session: FAIL - {e}")
            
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
        if self.mirror_mode:
            self.mirror_mode.close()
            logger.info(f"Module {self.name} closed")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
