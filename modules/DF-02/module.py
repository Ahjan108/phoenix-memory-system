#!/usr/bin/env python3
"""
DF-02 Module - Standard Interface Implementation
Phoenix Memory System - Text Chat Importer
"""

import json
import logging
import tempfile
import os
from datetime import datetime
from typing import Dict, Any, Optional
from df_02 import ChatImporter, generate_test_data

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Module:
    """Standard interface for DF-02 Text Chat Importer Module"""
    
    def __init__(self, config_path=None):
        """Initialize module with optional config"""
        self.name = "DF-02"
        self.version = "1.0.0"
        self.status = "initialized"
        self.chat_importer = None
        self.config = self._load_config(config_path) if config_path else {}
        
        # Initialize chat importer
        try:
            self.chat_importer = ChatImporter(config=self.config)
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
            if self.chat_importer:
                return {
                    "status": "healthy",
                    "module": self.name,
                    "version": self.version,
                    "supported_formats": self.chat_importer.supported_formats,
                    "default_format": self.chat_importer.default_format
                }
            else:
                return {
                    "status": "unhealthy",
                    "module": self.name,
                    "version": self.version,
                    "error": "Chat importer not initialized"
                }
        except Exception as e:
            return {
                "status": "unhealthy",
                "module": self.name,
                "version": self.version,
                "error": str(e)
            }
    
    def process(self, input_data):
        """Main processing function - Chat import operations"""
        try:
            operation = input_data.get('operation')
            params = input_data.get('params', {})
            
            if operation == 'parse_chat_file':
                file_path = params.get('file_path')
                format_type = params.get('format_type')
                result = self.chat_importer.parse_chat_file(file_path, format_type)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'batch_parse':
                directory_path = params.get('directory_path')
                output_file = params.get('output_file')
                result = self.chat_importer.batch_parse(directory_path, output_file)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'validate_data':
                parsed_data = params.get('parsed_data')
                result = self.chat_importer.validate_parsed_data(parsed_data)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'detect_format':
                content = params.get('content')
                result = self.chat_importer.detect_format(content)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'parse_timestamp':
                timestamp_str = params.get('timestamp_str')
                result = self.chat_importer.parse_timestamp(timestamp_str)
                return {"result": result.isoformat() if result else None, "status": "success", "operation": operation}
            
            else:
                return {"error": f"Unknown operation: {operation}", "status": "error"}
                
        except Exception as e:
            logger.error(f"Processing error: {e}")
            return {"error": str(e), "status": "error"}
    
    def _process_internal(self, data):
        """Internal processing logic"""
        # This is handled in the main process method
        pass
    
    def get_schema(self):
        """Return input/output schema"""
        return {
            "input": {
                "type": "object",
                "properties": {
                    "operation": {
                        "type": "string",
                        "enum": ["parse_chat_file", "batch_parse", "validate_data", "detect_format", "parse_timestamp"]
                    },
                    "params": {
                        "type": "object",
                        "properties": {
                            "file_path": {"type": "string"},
                            "directory_path": {"type": "string"},
                            "format_type": {"type": "string"},
                            "output_file": {"type": "string"},
                            "parsed_data": {"type": "object"},
                            "content": {"type": "string"},
                            "timestamp_str": {"type": "string"}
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
        test_results = []
        
        try:
            # Test 1: Module initialization
            test_module = Module()
            if test_module.status == "ready":
                passed += 1
                test_results.append({"test": "Module initialization", "status": "PASS"})
            else:
                failed += 1
                test_results.append({"test": "Module initialization", "status": "FAIL", "error": test_module.status})
            
            # Test 2: Health check
            health = test_module.health_check()
            if health["status"] == "healthy":
                passed += 1
                test_results.append({"test": "Health check", "status": "PASS"})
            else:
                failed += 1
                test_results.append({"test": "Health check", "status": "FAIL", "error": health.get("error")})
            
            # Test 3: Format detection
            test_content = "[12/25/2023 10:30:15] John: Hello!"
            result = test_module.process({
                "operation": "detect_format",
                "params": {"content": test_content}
            })
            if result["status"] == "success":
                passed += 1
                test_results.append({"test": "Format detection", "status": "PASS"})
            else:
                failed += 1
                test_results.append({"test": "Format detection", "status": "FAIL", "error": result.get("error")})
            
            # Test 4: Timestamp parsing
            result = test_module.process({
                "operation": "parse_timestamp",
                "params": {"timestamp_str": "12/25/2023 10:30:15"}
            })
            if result["status"] == "success":
                passed += 1
                test_results.append({"test": "Timestamp parsing", "status": "PASS"})
            else:
                failed += 1
                test_results.append({"test": "Timestamp parsing", "status": "FAIL", "error": result.get("error")})
            
            # Test 5: Create test file and parse
            test_data = generate_test_data()
            with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
                f.write(test_data[0]['content'])
                test_file = f.name
            
            try:
                result = test_module.process({
                    "operation": "parse_chat_file",
                    "params": {"file_path": test_file}
                })
                if result["status"] == "success":
                    passed += 1
                    test_results.append({"test": "Chat file parsing", "status": "PASS"})
                else:
                    failed += 1
                    test_results.append({"test": "Chat file parsing", "status": "FAIL", "error": result.get("error")})
            finally:
                os.unlink(test_file)
            
            # Test 6: Data validation
            sample_data = {
                "metadata": {"file_path": "test.txt"},
                "messages": [
                    {"username": "John", "message": "Hello", "timestamp": "2023-12-25T10:30:15"}
                ]
            }
            result = test_module.process({
                "operation": "validate_data",
                "params": {"parsed_data": sample_data}
            })
            if result["status"] == "success":
                passed += 1
                test_results.append({"test": "Data validation", "status": "PASS"})
            else:
                failed += 1
                test_results.append({"test": "Data validation", "status": "FAIL", "error": result.get("error")})
            
            # Test 7: Batch processing (with temp directory)
            with tempfile.TemporaryDirectory() as temp_dir:
                # Create test files
                for i, data in enumerate(test_data[:2]):
                    test_file = os.path.join(temp_dir, data['filename'])
                    with open(test_file, 'w') as f:
                        f.write(data['content'])
                
                result = test_module.process({
                    "operation": "batch_parse",
                    "params": {"directory_path": temp_dir}
                })
                if result["status"] == "success":
                    passed += 1
                    test_results.append({"test": "Batch processing", "status": "PASS"})
                else:
                    failed += 1
                    test_results.append({"test": "Batch processing", "status": "FAIL", "error": result.get("error")})
            
            # Test 8: Error handling
            result = test_module.process({
                "operation": "parse_chat_file",
                "params": {"file_path": "nonexistent_file.txt"}
            })
            if result["status"] == "error":
                passed += 1
                test_results.append({"test": "Error handling", "status": "PASS"})
            else:
                failed += 1
                test_results.append({"test": "Error handling", "status": "FAIL"})
            
            # Test 9: Schema validation
            schema = test_module.get_schema()
            if schema and "input" in schema and "output" in schema:
                passed += 1
                test_results.append({"test": "Schema validation", "status": "PASS"})
            else:
                failed += 1
                test_results.append({"test": "Schema validation", "status": "FAIL"})
            
            # Test 10: Supported formats
            if hasattr(test_module.chat_importer, 'supported_formats'):
                passed += 1
                test_results.append({"test": "Supported formats", "status": "PASS"})
            else:
                failed += 1
                test_results.append({"test": "Supported formats", "status": "FAIL"})
            
        except Exception as e:
            failed += 1
            test_results.append({"test": "Test execution", "status": "FAIL", "error": str(e)})
        
        return {
            "passed": passed,
            "failed": failed,
            "total": passed + failed,
            "test_results": test_results
        }
    
    def close(self):
        """Clean up resources"""
        self.status = "closed"
        logger.info(f"Module {self.name} closed")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
