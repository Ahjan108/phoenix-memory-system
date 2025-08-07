#!/usr/bin/env python3
"""
DF-04 Module - Standard Interface Implementation
Phoenix Memory System - Markdown Chat Importer
"""

import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from df_04 import MarkdownChatImporter, generate_test_data

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Module:
    """Standard interface for DF-04 Markdown Chat Importer Module"""
    
    def __init__(self, config_path=None):
        """Initialize module with optional config"""
        self.name = "DF-04"
        self.version = "1.0.0"
        self.status = "initialized"
        self.importer = None
        self.config = self._load_config(config_path) if config_path else {}
        
        try:
            self.importer = MarkdownChatImporter(config=self.config)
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
            if self.importer:
                stats = self.importer.get_import_stats()
                return {
                    "status": "healthy",
                    "module": self.name,
                    "version": self.version,
                    "importer_status": "ready",
                    "supported_formats": stats.get('supported_formats', []),
                    "stats": stats
                }
            else:
                return {
                    "status": "unhealthy",
                    "module": self.name,
                    "version": self.version,
                    "error": "Importer not initialized"
                }
        except Exception as e:
            return {
                "status": "unhealthy",
                "module": self.name,
                "version": self.version,
                "error": str(e)
            }
    
    def process(self, input_data):
        """Main processing function - Markdown import operations"""
        try:
            operation = input_data.get('operation')
            params = input_data.get('params', {})
            
            if operation == 'import_markdown_file':
                file_path = params.get('file_path')
                if not file_path:
                    return {"status": "error", "error": "file_path parameter required"}
                
                result = self.importer.import_markdown_file(file_path)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'import_markdown_data':
                markdown_data = params.get('markdown_data')
                if not markdown_data:
                    return {"status": "error", "error": "markdown_data parameter required"}
                
                result = self.importer.import_markdown_data(markdown_data)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'detect_format':
                markdown_data = params.get('markdown_data')
                if not markdown_data:
                    return {"status": "error", "error": "markdown_data parameter required"}
                
                format_type = self.importer.detect_format(markdown_data)
                return {
                    "status": "success",
                    "operation": operation,
                    "format_detected": format_type,
                    "supported_formats": self.importer.supported_formats
                }
            
            elif operation == 'extract_code_blocks':
                markdown_data = params.get('markdown_data')
                if not markdown_data:
                    return {"status": "error", "error": "markdown_data parameter required"}
                
                code_blocks = self.importer.extract_code_blocks(markdown_data)
                return {"result": code_blocks, "status": "success", "operation": operation}
            
            elif operation == 'extract_metadata':
                markdown_data = params.get('markdown_data')
                if not markdown_data:
                    return {"status": "error", "error": "markdown_data parameter required"}
                
                metadata = self.importer.extract_metadata(markdown_data)
                return {"result": metadata, "status": "success", "operation": operation}
            
            elif operation == 'get_stats':
                stats = self.importer.get_import_stats()
                return {"result": stats, "status": "success", "operation": operation}
            
            else:
                return {
                    "status": "error",
                    "error": f"Unknown operation: {operation}",
                    "available_operations": [
                        "import_markdown_file",
                        "import_markdown_data", 
                        "detect_format",
                        "extract_code_blocks",
                        "extract_metadata",
                        "get_stats"
                    ]
                }
                
        except Exception as e:
            logger.error(f"Processing error: {e}")
            return {
                "status": "error",
                "error": str(e),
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
                        "enum": ["import_markdown_file", "import_markdown_data", "detect_format", "extract_code_blocks", "extract_metadata", "get_stats"]
                    },
                    "params": {
                        "type": "object",
                        "properties": {
                            "file_path": {"type": "string", "description": "Path to Markdown file"},
                            "markdown_data": {"type": "string", "description": "Markdown text to import"}
                        }
                    }
                }
            },
            "output": {
                "type": "object",
                "properties": {
                    "status": {"type": "string"},
                    "operation": {"type": "string"},
                    "result": {"type": "object"},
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
            if self.status == "ready":
                passed += 1
            else:
                failed += 1
            
            # Test 2: Health check
            health = self.health_check()
            if health["status"] == "healthy":
                passed += 1
            else:
                failed += 1
            
            # Test 3: Format detection
            test_data = generate_test_data()
            result = self.process({
                "operation": "detect_format",
                "params": {"markdown_data": test_data['discord_md']}
            })
            if result["status"] == "success":
                passed += 1
            else:
                failed += 1
            
            # Test 4: Import markdown data
            result = self.process({
                "operation": "import_markdown_data",
                "params": {"markdown_data": test_data['slack_md']}
            })
            if result["status"] == "success":
                passed += 1
            else:
                failed += 1
            
            # Test 5: Extract code blocks
            result = self.process({
                "operation": "extract_code_blocks",
                "params": {"markdown_data": test_data['github_md']}
            })
            if result["status"] == "success":
                passed += 1
            else:
                failed += 1
                
        except Exception as e:
            logger.error(f"Test error: {e}")
            failed += 1
        
        return {"passed": passed, "failed": failed, "total": passed + failed}
    
    def close(self):
        """Clean up resources"""
        try:
            if self.importer:
                self.importer.cleanup()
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