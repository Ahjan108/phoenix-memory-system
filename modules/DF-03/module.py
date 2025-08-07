#!/usr/bin/env python3
"""
DF-03 Module - Standard Interface Implementation
Phoenix Memory System - JSON Chat Importer
"""

import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from df_03 import JSONChatImporter, generate_test_data

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Module:
    """Standard interface for DF-03 JSON Chat Importer Module"""
    
    def __init__(self, config_path=None):
        """Initialize module with optional config"""
        self.name = "DF-03"
        self.version = "1.0.0"
        self.description = "JSON Chat Importer for Phoenix Memory System"
        self.config = self.load_config(config_path)
        self.importer = JSONChatImporter(self.config)
        self.initialized = True
        logger.info(f"Initialized {self.name} v{self.version}")
    
    def load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """Load configuration from file or use defaults"""
        if config_path and Path(config_path).exists():
            try:
                with open(config_path, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Failed to load config from {config_path}: {e}")
        
        return self.get_default_config()
    
    def get_default_config(self) -> Dict[str, Any]:
        """Return default configuration"""
        return {
            "supported_formats": ["slack", "discord", "telegram", "whatsapp", "generic"],
            "max_file_size": 100 * 1024 * 1024,  # 100MB
            "encoding": "utf-8",
            "require_timestamp": True,
            "require_sender": True,
            "allow_anonymous": False,
            "debug": False
        }
    
    def health_check(self) -> Dict[str, Any]:
        """Check module health status"""
        try:
            # Test basic functionality
            test_data = {
                "messages": [
                    {
                        "id": "test1",
                        "content": "Hello world",
                        "author": "test_user",
                        "timestamp": "2023-01-01T10:00:00Z"
                    }
                ]
            }
            
            validation = self.importer.validate_json(test_data)
            
            return {
                "status": "healthy",
                "module": self.name,
                "version": self.version,
                "importer_status": "ready",
                "supported_formats": self.importer.supported_formats,
                "validation_test": validation.get('valid', False),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return {
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def process(self, input_data):
        """Main processing function - JSON chat import operations"""
        try:
            operation = input_data.get('operation')
            params = input_data.get('params', {})
            
            if operation == 'import_json_file':
                file_path = params.get('file_path')
                if not file_path:
                    return {"status": "error", "message": "file_path is required"}
                
                result = self.importer.import_json_file(file_path)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'get_session':
                session_id = params.get('session_id')
                if not session_id:
                    return {"status": "error", "message": "session_id is required"}
                
                session = self.importer.get_session(session_id)
                if session:
                    return {
                        "result": {
                            "session_id": session.session_id,
                            "title": session.title,
                            "message_count": len(session.messages),
                            "participants": session.participants
                        },
                        "status": "success",
                        "operation": operation
                    }
                else:
                    return {"status": "error", "message": "Session not found"}
            
            elif operation == 'list_sessions':
                sessions = self.importer.list_sessions()
                return {"result": sessions, "status": "success", "operation": operation}
            
            elif operation == 'search_messages':
                query = params.get('query')
                session_id = params.get('session_id')
                
                if not query:
                    return {"status": "error", "message": "query is required"}
                
                messages = self.importer.search_messages(query, session_id)
                return {"result": messages, "status": "success", "operation": operation}
            
            elif operation == 'get_statistics':
                stats = self.importer.get_statistics()
                return {"result": stats, "status": "success", "operation": operation}
            
            else:
                return {
                    "status": "error",
                    "message": f"Unknown operation: {operation}",
                    "supported_operations": [
                        "import_json_file",
                        "get_session", 
                        "list_sessions",
                        "search_messages",
                        "get_statistics"
                    ]
                }
                
        except Exception as e:
            logger.error(f"Processing failed: {e}")
            return {
                "status": "error",
                "message": str(e),
                "operation": operation
            }
    
    def get_schema(self):
        """Return input/output schema"""
        return {
            "input": {
                "type": "object",
                "required": ["operation"],
                "properties": {
                    "operation": {
                        "type": "string",
                        "enum": [
                            "import_json_file",
                            "get_session",
                            "list_sessions", 
                            "search_messages",
                            "get_statistics"
                        ],
                        "description": "Operation to perform"
                    },
                    "params": {
                        "type": "object",
                        "description": "Operation parameters"
                    }
                }
            },
            "output": {
                "type": "object",
                "properties": {
                    "status": {"type": "string"},
                    "result": {"type": "object"},
                    "operation": {"type": "string"},
                    "message": {"type": "string"}
                }
            }
        }
    
    def test(self):
        """Run self-tests"""
        passed = 0
        failed = 0
        errors = []
        
        try:
            # Test 1: Health check
            health = self.health_check()
            if health.get('status') == 'healthy':
                passed += 1
            else:
                failed += 1
                errors.append(f"Health check failed: {health}")
            
            # Test 2: Generate test data
            test_data = generate_test_data()
            if len(test_data) > 0:
                passed += 1
            else:
                failed += 1
                errors.append("Test data generation failed")
            
            # Test 3: List sessions (should work even if empty)
            try:
                sessions = self.importer.list_sessions()
                passed += 1
            except Exception as e:
                failed += 1
                errors.append(f"List sessions failed: {e}")
            
            # Test 4: Get statistics
            try:
                stats = self.importer.get_statistics()
                if isinstance(stats, dict):
                    passed += 1
                else:
                    failed += 1
                    errors.append("Statistics not returned as dict")
            except Exception as e:
                failed += 1
                errors.append(f"Get statistics failed: {e}")
            
            # Test 5: Search messages (should work even if empty)
            try:
                messages = self.importer.search_messages("test")
                passed += 1
            except Exception as e:
                failed += 1
                errors.append(f"Search messages failed: {e}")
            
        except Exception as e:
            failed += 1
            errors.append(f"Test execution failed: {e}")
        
        return {
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "total": passed + failed
        }
    
    def close(self):
        """Clean up resources"""
        if self.importer:
            self.importer.close()
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
