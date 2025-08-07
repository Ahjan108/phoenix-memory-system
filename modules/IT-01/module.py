#!/usr/bin/env python3
"""
IT-01 Module - Standard Interface Implementation
Phoenix Memory System - Integration Hub
"""

import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from it_01 import IntegrationHub, generate_test_data

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Module:
    """Standard interface for IT-01 Integration Hub Module"""
    
    def __init__(self, config_path=None):
        """Initialize module with optional config"""
        self.name = "IT-01"
        self.version = "1.0.0"
        self.status = "initialized"
        self.hub = None
        self.config = self._load_config(config_path) if config_path else {}
        
        try:
            self.hub = IntegrationHub(config=self.config)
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
            if self.hub:
                hub_health = self.hub.health_check()
                return {
                    "status": "healthy",
                    "module": self.name,
                    "version": self.version,
                    "hub_status": hub_health
                }
            else:
                return {
                    "status": "unhealthy",
                    "module": self.name,
                    "version": self.version,
                    "error": "Integration hub not initialized"
                }
        except Exception as e:
            return {
                "status": "unhealthy",
                "module": self.name,
                "version": self.version,
                "error": str(e)
            }
    
    def process(self, input_data):
        """Main processing function - Integration Hub operations"""
        try:
            operation = input_data.get('operation')
            params = input_data.get('params', {})
            
            if operation == 'register_module':
                module_id = params.get('module_id')
                module_info = params.get('module_info', {})
                self.hub.register_module(module_id, module_info)
                return {"result": "module_registered", "status": "success", "operation": operation}
            
            elif operation == 'unregister_module':
                module_id = params.get('module_id')
                self.hub.unregister_module(module_id)
                return {"result": "module_unregistered", "status": "success", "operation": operation}
            
            elif operation == 'send_message':
                source = params.get('source')
                destination = params.get('destination')
                message_type = params.get('message_type')
                payload = params.get('payload', {})
                priority = params.get('priority', 0)
                ttl = params.get('ttl')
                
                message_id = self.hub.send_message(source, destination, message_type, payload, priority, ttl)
                return {"result": message_id, "status": "success", "operation": operation}
            
            elif operation == 'broadcast_message':
                source = params.get('source')
                message_type = params.get('message_type')
                payload = params.get('payload', {})
                
                message_id = self.hub.broadcast_message(source, message_type, payload)
                return {"result": message_id, "status": "success", "operation": operation}
            
            elif operation == 'subscribe_to_module':
                subscriber_id = params.get('subscriber_id')
                target_module = params.get('target_module')
                # Note: callback would need to be handled differently in real implementation
                self.hub.subscribe_to_module(subscriber_id, target_module, lambda msg: None)
                return {"result": "subscribed", "status": "success", "operation": operation}
            
            elif operation == 'add_routing_rule':
                rule = params.get('rule', {})
                self.hub.add_routing_rule(rule)
                return {"result": "rule_added", "status": "success", "operation": operation}
            
            elif operation == 'get_module_status':
                module_id = params.get('module_id')
                status = self.hub.get_module_status(module_id)
                return {"result": status, "status": "success", "operation": operation}
            
            elif operation == 'get_all_modules':
                modules = self.hub.get_all_modules()
                return {"result": modules, "status": "success", "operation": operation}
            
            elif operation == 'get_hub_stats':
                stats = self.hub.get_hub_stats()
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
                        "register_module", "unregister_module", "send_message", 
                        "broadcast_message", "subscribe_to_module", "add_routing_rule",
                        "get_module_status", "get_all_modules", "get_hub_stats"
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
            
            # Test 3: Register module
            try:
                result = self.process({
                    'operation': 'register_module',
                    'params': {
                        'module_id': 'TEST-01',
                        'module_info': {'name': 'Test Module', 'type': 'test'}
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Register module: PASS")
                else:
                    failed += 1
                    test_results.append(f"Register module: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Register module: FAIL - {e}")
            
            # Test 4: Send message
            try:
                result = self.process({
                    'operation': 'send_message',
                    'params': {
                        'source': 'TEST-01',
                        'destination': 'TEST-02',
                        'message_type': 'test_message',
                        'payload': {'test': 'data'}
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Send message: PASS")
                else:
                    failed += 1
                    test_results.append(f"Send message: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Send message: FAIL - {e}")
            
            # Test 5: Broadcast message
            try:
                result = self.process({
                    'operation': 'broadcast_message',
                    'params': {
                        'source': 'TEST-01',
                        'message_type': 'broadcast_test',
                        'payload': {'broadcast': 'data'}
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Broadcast message: PASS")
                else:
                    failed += 1
                    test_results.append(f"Broadcast message: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Broadcast message: FAIL - {e}")
            
            # Test 6: Get module status
            try:
                result = self.process({
                    'operation': 'get_module_status',
                    'params': {'module_id': 'TEST-01'}
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Get module status: PASS")
                else:
                    failed += 1
                    test_results.append(f"Get module status: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Get module status: FAIL - {e}")
            
            # Test 7: Get all modules
            try:
                result = self.process({
                    'operation': 'get_all_modules',
                    'params': {}
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Get all modules: PASS")
                else:
                    failed += 1
                    test_results.append(f"Get all modules: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Get all modules: FAIL - {e}")
            
            # Test 8: Get hub stats
            try:
                result = self.process({
                    'operation': 'get_hub_stats',
                    'params': {}
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Get hub stats: PASS")
                else:
                    failed += 1
                    test_results.append(f"Get hub stats: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Get hub stats: FAIL - {e}")
            
            # Test 9: Add routing rule
            try:
                result = self.process({
                    'operation': 'add_routing_rule',
                    'params': {
                        'rule': {
                            'name': 'test_rule',
                            'condition': 'message_type == "test"',
                            'action': 'forward_to_ai'
                        }
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Add routing rule: PASS")
                else:
                    failed += 1
                    test_results.append(f"Add routing rule: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Add routing rule: FAIL - {e}")
            
            # Test 10: Unregister module
            try:
                result = self.process({
                    'operation': 'unregister_module',
                    'params': {'module_id': 'TEST-01'}
                })
                if result['status'] == 'success':
                    passed += 1
                    test_results.append("Unregister module: PASS")
                else:
                    failed += 1
                    test_results.append(f"Unregister module: FAIL - {result.get('error', 'Unknown error')}")
            except Exception as e:
                failed += 1
                test_results.append(f"Unregister module: FAIL - {e}")
            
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
        """Close integration hub"""
        if self.hub:
            self.hub.shutdown()
            logger.info(f"Module {self.name} closed")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
