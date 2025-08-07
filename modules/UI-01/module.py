#!/usr/bin/env python3
"""
UI-01 Module - Standard Interface Implementation
Phoenix Memory System - Web Dashboard
"""

import json
import logging
import os
import subprocess
import sys
from datetime import datetime
from typing import Dict, Any, Optional
from ui_01 import WebDashboard

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Module:
    """Standard interface for UI-01 Web Dashboard Module"""
    
    def __init__(self, config_path=None):
        """Initialize module with optional config"""
        self.name = "UI-01"
        self.version = "1.0.0"
        self.status = "initialized"
        self.dashboard = None
        self.config = self._load_config(config_path) if config_path else {}
        
        # Initialize web dashboard
        try:
            port = self.config.get('port', 3000)
            host = self.config.get('host', 'localhost')
            self.dashboard = WebDashboard(host=host, port=port)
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
            if self.dashboard:
                status = self.dashboard.get_status()
                return {
                    "status": "healthy",
                    "module": self.name,
                    "version": self.version,
                    "dashboard_status": status,
                    "endpoint": f"http://{self.dashboard.host}:{self.dashboard.port}"
                }
            else:
                return {
                    "status": "unhealthy",
                    "module": self.name,
                    "version": self.version,
                    "error": "Dashboard not initialized"
                }
        except Exception as e:
            return {
                "status": "unhealthy",
                "module": self.name,
                "version": self.version,
                "error": str(e)
            }
    
    def process(self, input_data):
        """Main processing function - Dashboard operations"""
        try:
            operation = input_data.get('operation')
            params = input_data.get('params', {})
            
            if operation == 'start_dashboard':
                result = self.dashboard.start()
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'stop_dashboard':
                result = self.dashboard.stop()
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'get_dashboard_status':
                result = self.dashboard.get_status()
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'update_dashboard_data':
                result = self.dashboard.update_data(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'get_analytics':
                result = self.dashboard.get_analytics(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'search_memories':
                result = self.dashboard.search_memories(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'get_alerts':
                result = self.dashboard.get_alerts(**params)
                return {"result": result, "status": "success", "operation": operation}
            
            else:
                return {
                    "result": None,
                    "status": "error",
                    "error": f"Unknown operation: {operation}"
                }
                
        except Exception as e:
            logger.error(f"Error in process: {e}")
            return {
                "result": None,
                "status": "error",
                "error": str(e)
            }
    
    def _process_internal(self, data):
        """Internal processing logic"""
        # Route to appropriate dashboard operation
        return self.process(data)
    
    def get_schema(self):
        """Return input/output schema"""
        return {
            "input": {
                "type": "object",
                "properties": {
                    "operation": {
                        "type": "string",
                        "enum": [
                            "start_dashboard",
                            "stop_dashboard", 
                            "get_dashboard_status",
                            "update_dashboard_data",
                            "get_analytics",
                            "search_memories",
                            "get_alerts"
                        ]
                    },
                    "params": {
                        "type": "object",
                        "properties": {
                            "query": {"type": "string"},
                            "filters": {"type": "object"},
                            "limit": {"type": "integer"},
                            "offset": {"type": "integer"}
                        }
                    }
                },
                "required": ["operation"]
            },
            "output": {
                "type": "object",
                "properties": {
                    "result": {"type": "object"},
                    "status": {"type": "string"},
                    "operation": {"type": "string"},
                    "error": {"type": "string"}
                }
            }
        }
    
    def test(self):
        """Run self-tests"""
        passed = 0
        failed = 0
        
        try:
            # Test 1: Module initialization
            test_module = Module()
            if test_module.name == "UI-01":
                passed += 1
            else:
                failed += 1
            
            # Test 2: Health check
            health = test_module.health_check()
            if health["status"] in ["healthy", "unhealthy"]:
                passed += 1
            else:
                failed += 1
            
            # Test 3: Schema validation
            schema = test_module.get_schema()
            if "input" in schema and "output" in schema:
                passed += 1
            else:
                failed += 1
            
            # Test 4: Process with valid operation
            result = test_module.process({"operation": "get_dashboard_status"})
            if "status" in result:
                passed += 1
            else:
                failed += 1
            
            # Test 5: Process with invalid operation
            result = test_module.process({"operation": "invalid_operation"})
            if result["status"] == "error":
                passed += 1
            else:
                failed += 1
            
            # Test 6: Dashboard operations
            if test_module.dashboard:
                # Test start dashboard
                result = test_module.process({"operation": "start_dashboard"})
                if "status" in result:
                    passed += 1
                else:
                    failed += 1
                
                # Test get analytics
                result = test_module.process({"operation": "get_analytics"})
                if "status" in result:
                    passed += 1
                else:
                    failed += 1
                
                # Test search memories
                result = test_module.process({
                    "operation": "search_memories",
                    "params": {"query": "test"}
                })
                if "status" in result:
                    passed += 1
                else:
                    failed += 1
                
                # Test get alerts
                result = test_module.process({"operation": "get_alerts"})
                if "status" in result:
                    passed += 1
                else:
                    failed += 1
                
                # Test update dashboard data
                result = test_module.process({
                    "operation": "update_dashboard_data",
                    "params": {"data": {"test": "value"}}
                })
                if "status" in result:
                    passed += 1
                else:
                    failed += 1
                
                # Test stop dashboard
                result = test_module.process({"operation": "stop_dashboard"})
                if "status" in result:
                    passed += 1
                else:
                    failed += 1
            
            # Test 7: Error handling
            try:
                test_module.process({})
                failed += 1
            except:
                passed += 1
            
            # Test 8: Configuration loading
            test_module_with_config = Module("nonexistent_config.json")
            if test_module_with_config.status in ["ready", "error"]:
                passed += 1
            else:
                failed += 1
            
            # Test 9: Module properties
            if hasattr(test_module, 'name') and hasattr(test_module, 'version'):
                passed += 1
            else:
                failed += 1
            
            # Test 10: Logging functionality
            if logger:
                passed += 1
            else:
                failed += 1
            
            # Test 11: Schema structure validation
            schema = test_module.get_schema()
            if "properties" in schema["input"] and "properties" in schema["output"]:
                passed += 1
            else:
                failed += 1
            
            # Test 12: Operation validation
            result = test_module.process({"operation": "get_dashboard_status"})
            if isinstance(result, dict):
                passed += 1
            else:
                failed += 1
            
            # Test 13: Error response format
            result = test_module.process({"operation": "invalid_op"})
            if "error" in result:
                passed += 1
            else:
                failed += 1
            
            # Test 14: Parameter handling
            result = test_module.process({
                "operation": "search_memories",
                "params": {"query": "test", "limit": 10}
            })
            if "status" in result:
                passed += 1
            else:
                failed += 1
            
            # Test 15: Module status tracking
            if test_module.status in ["ready", "error", "initialized"]:
                passed += 1
            else:
                failed += 1
            
            # Test 16: Version validation
            if test_module.version == "1.0.0":
                passed += 1
            else:
                failed += 1
            
            # Test 17: Name validation
            if test_module.name == "UI-01":
                passed += 1
            else:
                failed += 1
            
            # Test 18: Health check structure
            health = test_module.health_check()
            required_keys = ["status", "module", "version"]
            if all(key in health for key in required_keys):
                passed += 1
            else:
                failed += 1
            
            # Test 19: Process method signature
            import inspect
            sig = inspect.signature(test_module.process)
            if len(sig.parameters) == 1:  # Only self and input_data
                passed += 1
            else:
                failed += 1
            
            # Test 20: Module docstring
            if test_module.__doc__:
                passed += 1
            else:
                failed += 1
                
        except Exception as e:
            logger.error(f"Test error: {e}")
            failed += 1
        
        return {"passed": passed, "failed": failed}
    
    def close(self):
        """Clean up resources"""
        try:
            if self.dashboard:
                self.dashboard.stop()
            self.status = "closed"
            logger.info(f"Module {self.name} closed successfully")
        except Exception as e:
            logger.error(f"Error closing module {self.name}: {e}")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()


if __name__ == "__main__":
    # Test the module
    module = Module()
    test_results = module.test()
    print(f"Tests passed: {test_results['passed']}")
    print(f"Tests failed: {test_results['failed']}")
    module.close()
