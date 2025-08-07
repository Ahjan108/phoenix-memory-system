#!/usr/bin/env python3
"""
DF-05 Module - Standard Interface Implementation
Phoenix Memory System - Data Validator
"""

import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from df_05 import DataValidator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Module:
    """Standard interface for DF-05 Data Validator Module"""
    
    def __init__(self, config_path=None):
        """Initialize module with optional config"""
        self.name = "DF-05"
        self.version = "1.0.0"
        self.status = "initialized"
        self.validator = None
        self.config = self._load_config(config_path) if config_path else {}
        
        # Initialize data validator
        db_path = self.config.get('db_path', 'phoenix_memory.db')
        
        try:
            self.validator = DataValidator(db_path=db_path)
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
            if self.validator:
                # Test database connection
                if self.validator.connect_database():
                    return {
                        "status": "healthy",
                        "module": self.name,
                        "version": self.version,
                        "database_status": "connected",
                        "validator_status": "ready"
                    }
                else:
                    return {
                        "status": "unhealthy",
                        "module": self.name,
                        "version": self.version,
                        "error": "Database connection failed"
                    }
            else:
                return {
                    "status": "unhealthy",
                    "module": self.name,
                    "version": self.version,
                    "error": "Validator not initialized"
                }
        except Exception as e:
            return {
                "status": "unhealthy",
                "module": self.name,
                "version": self.version,
                "error": str(e)
            }
    
    def process(self, input_data):
        """Main processing function - Data validation operations"""
        try:
            operation = input_data.get('operation')
            params = input_data.get('params', {})
            
            if operation == 'validate_table_schema':
                table_name = params.get('table_name')
                if not table_name:
                    return {"status": "error", "message": "table_name parameter required"}
                
                result = self.validator.validate_table_schema(table_name)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'validate_data_integrity':
                table_name = params.get('table_name')
                if not table_name:
                    return {"status": "error", "message": "table_name parameter required"}
                
                result = self.validator.validate_data_integrity(table_name)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'auto_fix_issues':
                table_name = params.get('table_name')
                if not table_name:
                    return {"status": "error", "message": "table_name parameter required"}
                
                result = self.validator.auto_fix_issues(table_name)
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'generate_validation_report':
                result = self.validator.generate_validation_report()
                return {"result": result, "status": "success", "operation": operation}
            
            elif operation == 'validate_batch':
                data_batch = params.get('data_batch', [])
                table_name = params.get('table_name')
                if not table_name:
                    return {"status": "error", "message": "table_name parameter required"}
                
                result = self.validator.validate_batch(data_batch, table_name)
                return {"result": result, "status": "success", "operation": operation}
            
            else:
                return {
                    "status": "error",
                    "message": f"Unknown operation: {operation}",
                    "available_operations": [
                        "validate_table_schema",
                        "validate_data_integrity", 
                        "auto_fix_issues",
                        "generate_validation_report",
                        "validate_batch"
                    ]
                }
                
        except Exception as e:
            logger.error(f"Processing failed: {e}")
            return {
                "status": "error",
                "message": str(e),
                "timestamp": datetime.now().isoformat()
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
                            "validate_table_schema",
                            "validate_data_integrity",
                            "auto_fix_issues", 
                            "generate_validation_report",
                            "validate_batch"
                        ],
                        "description": "The validation operation to perform"
                    },
                    "params": {
                        "type": "object",
                        "properties": {
                            "table_name": {
                                "type": "string",
                                "description": "Name of the table to validate"
                            },
                            "data_batch": {
                                "type": "array",
                                "description": "Batch of data to validate"
                            }
                        }
                    }
                }
            },
            "output": {
                "type": "object",
                "properties": {
                    "status": {"type": "string"},
                    "result": {"type": "object"},
                    "operation": {"type": "string"},
                    "timestamp": {"type": "string"}
                }
            }
        }
    
    def test(self):
        """Run self-tests"""
        from .test_df_05 import run_all_tests
        return run_all_tests()
    
    def close(self):
        """Close module resources"""
        if self.validator:
            self.validator.close()
            logger.info(f"Module {self.name} closed")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
