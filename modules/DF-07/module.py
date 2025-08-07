#!/usr/bin/env python3
"""
DF-07 Module - Standard Interface Implementation
Phoenix Memory System - Export System
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from df_07 import ExportSystem, ExportConfig

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Module:
    """Standard interface for DF-07 Export System Module"""
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize module with optional config"""
        self.name = "DF-07"
        self.version = "1.0.0"
        self.description = "Data export system with multiple format support"
        self.config = self.load_config(config_path)
        self.export_system = ExportSystem(self.config)
        self.initialized = True
        logger.info(f"Initialized {self.name} v{self.version}")
    
    def load_config(self, config_path: Optional[str]) -> Dict:
        """Load configuration from file or use defaults"""
        if config_path and Path(config_path).exists():
            with open(config_path, 'r') as f:
                return json.load(f)
        return self.get_default_config()
    
    def get_default_config(self) -> Dict:
        """Return default configuration"""
        return {
            "db_path": "phoenix_memory.db",
            "export_dir": "./exports",
            "max_records_per_file": 100000,
            "compression_enabled": True,
            "template_dir": "./templates",
            "preserve_relationships": True
        }
    
    def health_check(self) -> Dict[str, Any]:
        """Check module health status"""
        try:
            # Test export system functionality
            tables = self.export_system.get_available_tables()
            stats = self.export_system.get_export_statistics()
            
            return {
                "status": "healthy",
                "module": self.name,
                "version": self.version,
                "initialized": self.initialized,
                "available_tables": len(tables),
                "total_exports": stats.get('total_exports', 0),
                "supported_formats": stats.get('supported_formats', []),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return {
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Main processing function"""
        try:
            # Validate input
            if not self.validate_input(input_data):
                return {"status": "error", "message": "Invalid input"}
            
            operation = input_data.get('operation')
            params = input_data.get('params', {})
            
            if operation == 'export_table':
                table_name = params.get('table_name', '')
                format_type = params.get('format', 'json')
                output_path = params.get('output_path', f'./exports/{table_name}.{format_type}')
                
                # Create export config
                export_config = ExportConfig(
                    format=format_type,
                    output_path=output_path,
                    include_metadata=params.get('include_metadata', True),
                    compress=params.get('compress', False),
                    filters=params.get('filters'),
                    transformations=params.get('transformations')
                )
                
                result = self.export_system.export_data(table_name, export_config)
                return {"status": "success", "data": result.__dict__}
                
            elif operation == 'export_query':
                query = params.get('query', '')
                format_type = params.get('format', 'json')
                output_path = params.get('output_path', f'./exports/query_result.{format_type}')
                
                export_config = ExportConfig(
                    format=format_type,
                    output_path=output_path,
                    include_metadata=params.get('include_metadata', True),
                    compress=params.get('compress', False),
                    transformations=params.get('transformations')
                )
                
                result = self.export_system.export_filtered_data(query, export_config)
                return {"status": "success", "data": result.__dict__}
                
            elif operation == 'batch_export':
                tables = params.get('tables', [])
                format_type = params.get('format', 'json')
                output_pattern = params.get('output_pattern', './exports/{table}.' + format_type)
                
                base_config = ExportConfig(
                    format=format_type,
                    output_path=output_pattern,
                    include_metadata=params.get('include_metadata', True),
                    compress=params.get('compress', False),
                    transformations=params.get('transformations')
                )
                
                results = self.export_system.batch_export(tables, base_config)
                return {"status": "success", "data": [r.__dict__ for r in results]}
                
            elif operation == 'list_tables':
                tables = self.export_system.get_available_tables()
                return {"status": "success", "data": {"tables": tables}}
                
            elif operation == 'get_table_schema':
                table_name = params.get('table_name', '')
                schema = self.export_system.get_table_schema(table_name)
                return {"status": "success", "data": schema}
                
            elif operation == 'create_template':
                template_name = params.get('template_name', '')
                template_content = params.get('template_content', '')
                format_type = params.get('format', 'html')
                
                success = self.export_system.create_export_template(
                    template_name, template_content, format_type
                )
                return {"status": "success" if success else "error", 
                       "data": {"created": success}}
                
            elif operation == 'get_statistics':
                stats = self.export_system.get_export_statistics()
                return {"status": "success", "data": stats}
                
            else:
                return {
                    "status": "error",
                    "message": f"Unknown operation: {operation}",
                    "available_operations": [
                        "export_table", "export_query", "batch_export",
                        "list_tables", "get_table_schema", "create_template",
                        "get_statistics"
                    ]
                }
            
        except Exception as e:
            logger.error(f"Processing failed: {e}")
            return {
                "status": "error",
                "message": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def validate_input(self, input_data: Dict) -> bool:
        """Validate input against schema"""
        required_fields = self.get_schema()["input"].get("required", [])
        return all(field in input_data for field in required_fields)
    
    def get_schema(self) -> Dict[str, Any]:
        """Return input/output schema"""
        return {
            "input": {
                "type": "object",
                "required": ["operation"],
                "properties": {
                    "operation": {
                        "type": "string",
                        "enum": [
                            "export_table", "export_query", "batch_export",
                            "list_tables", "get_table_schema", "create_template",
                            "get_statistics"
                        ],
                        "description": "Export operation to perform"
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
                    "data": {"type": "object"},
                    "timestamp": {"type": "string"}
                }
            }
        }
    
    def test(self) -> Dict[str, int]:
        """Run self-tests"""
        passed = 0
        failed = 0
        results = []
        
        try:
            # Test 1: Health check
            health = self.health_check()
            if health['status'] == 'healthy':
                passed += 1
                results.append("Health check: PASS")
            else:
                failed += 1
                results.append(f"Health check: FAIL - {health.get('error', 'Unknown error')}")
            
            # Test 2: List tables
            try:
                result = self.process({'operation': 'list_tables'})
                if result['status'] == 'success':
                    passed += 1
                    results.append("List tables: PASS")
                else:
                    failed += 1
                    results.append(f"List tables: FAIL - {result.get('message', 'Unknown error')}")
            except Exception as e:
                failed += 1
                results.append(f"List tables: FAIL - {e}")
            
            # Test 3: Get statistics
            try:
                result = self.process({'operation': 'get_statistics'})
                if result['status'] == 'success':
                    passed += 1
                    results.append("Get statistics: PASS")
                else:
                    failed += 1
                    results.append(f"Get statistics: FAIL - {result.get('message', 'Unknown error')}")
            except Exception as e:
                failed += 1
                results.append(f"Get statistics: FAIL - {e}")
            
            # Test 4: Get table schema (for a known table)
            try:
                tables_result = self.process({'operation': 'list_tables'})
                if tables_result['status'] == 'success' and tables_result['data']['tables']:
                    test_table = tables_result['data']['tables'][0]
                    result = self.process({
                        'operation': 'get_table_schema',
                        'params': {'table_name': test_table}
                    })
                    if result['status'] == 'success':
                        passed += 1
                        results.append("Get table schema: PASS")
                    else:
                        failed += 1
                        results.append(f"Get table schema: FAIL - {result.get('message', 'Unknown error')}")
                else:
                    passed += 1
                    results.append("Get table schema: PASS (no tables to test)")
            except Exception as e:
                failed += 1
                results.append(f"Get table schema: FAIL - {e}")
            
            # Test 5: Create template
            try:
                result = self.process({
                    'operation': 'create_template',
                    'params': {
                        'template_name': 'test_template',
                        'template_content': '<html><body>{{data}}</body></html>',
                        'format': 'html'
                    }
                })
                if result['status'] == 'success':
                    passed += 1
                    results.append("Create template: PASS")
                else:
                    failed += 1
                    results.append(f"Create template: FAIL - {result.get('message', 'Unknown error')}")
            except Exception as e:
                failed += 1
                results.append(f"Create template: FAIL - {e}")
            
        except Exception as e:
            failed += 1
            results.append(f"Test suite error: {e}")
        
        logger.info(f"Test results: {passed} passed, {failed} failed")
        for result in results:
            logger.info(f"  {result}")
        
        return {"passed": passed, "failed": failed, "results": results}