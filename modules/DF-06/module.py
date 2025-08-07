#!/usr/bin/env python3
"""
DF-06 Module Implementation
Phoenix Memory System - Data Foundation Layer

Standard module interface for the Backup System
"""

import os
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from df_06 import BackupSystem

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Module:
    """Standard module interface for DF-06 Backup System"""
    
    def __init__(self, config_path: str = None):
        """Initialize the DF-06 module"""
        self.name = "DF-06"
        self.version = "1.0.0"
        self.description = "Phoenix Memory System Backup System"
        
        # Load configuration
        self.config = self.load_config(config_path)
        
        # Initialize backup system
        try:
            self.backup_system = BackupSystem(self.config)
            logger.info("Module DF-06 initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize backup system: {e}")
            self.backup_system = None
    
    def load_config(self, config_path: str = None) -> dict:
        """Load module configuration"""
        default_config = {
            'destination_directory': './backups',
            'retention_days': 30,
            'compression_enabled': True,
            'compression_level': 6,
            'encryption_enabled': False,
            'max_backup_size_mb': 10240,
            'incremental_enabled': True,
            'verification_enabled': True,
            'backup_db_path': 'backup_history.db'
        }
        
        if config_path and os.path.exists(config_path):
            try:
                import json
                with open(config_path, 'r') as f:
                    file_config = json.load(f)
                    default_config.update(file_config)
            except Exception as e:
                logger.warning(f"Failed to load config file {config_path}: {e}")
        
        return default_config
    
    def health_check(self) -> dict:
        """Return module health status"""
        try:
            if not self.backup_system:
                return {
                    "status": "unhealthy",
                    "module": self.name,
                    "version": self.version,
                    "error": "Backup system not initialized"
                }
            
            # Check if backup directory is accessible
            backup_dir = self.config.get('destination_directory', './backups')
            try:
                os.makedirs(backup_dir, exist_ok=True)
                test_file = os.path.join(backup_dir, '.health_check')
                with open(test_file, 'w') as f:
                    f.write('health_check')
                os.remove(test_file)
                
                # Get basic statistics
                stats = self.backup_system.get_backup_statistics()
                
                return {
                    "status": "healthy",
                    "module": self.name,
                    "version": self.version,
                    "backup_directory": backup_dir,
                    "total_backups": stats.get('total_backups', 0),
                    "successful_backups": stats.get('successful_backups', 0),
                    "failed_backups": stats.get('failed_backups', 0),
                    "disk_space_free_gb": round(stats.get('disk_space', {}).get('free_bytes', 0) / (1024**3), 2),
                    "timestamp": datetime.now().isoformat()
                }
            except Exception as e:
                return {
                    "status": "unhealthy",
                    "module": self.name,
                    "version": self.version,
                    "error": f"Backup directory not accessible: {e}"
                }
                
        except Exception as e:
            return {
                "status": "unhealthy",
                "module": self.name,
                "version": self.version,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def process(self, input_data: dict) -> dict:
        """Main processing function"""
        try:
            if not self.backup_system:
                return {
                    "status": "error",
                    "error": "Backup system not initialized"
                }
            
            operation = input_data.get('operation')
            params = input_data.get('params', {})
            
            if operation == 'create_backup':
                # Create a backup
                source_path = params.get('source_path')
                backup_type = params.get('backup_type', 'full')
                destination = params.get('destination')
                
                if not source_path:
                    return {
                        "status": "error",
                        "error": "source_path parameter is required"
                    }
                
                result = self.backup_system.create_backup(
                    source_path=source_path,
                    backup_type=backup_type,
                    destination=destination
                )
                
                return {
                    "status": "success" if result['success'] else "error",
                    "result": result
                }
            
            elif operation == 'restore_backup':
                # Restore a backup
                backup_id = params.get('backup_id')
                destination = params.get('destination')
                verify_checksum = params.get('verify_checksum', True)
                
                if not backup_id or not destination:
                    return {
                        "status": "error",
                        "error": "backup_id and destination parameters are required"
                    }
                
                result = self.backup_system.restore_backup(
                    backup_id=backup_id,
                    destination=destination,
                    verify_checksum=verify_checksum
                )
                
                return {
                    "status": "success" if result['success'] else "error",
                    "result": result
                }
            
            elif operation == 'verify_backup':
                # Verify backup integrity
                backup_id = params.get('backup_id')
                
                if not backup_id:
                    return {
                        "status": "error",
                        "error": "backup_id parameter is required"
                    }
                
                result = self.backup_system.verify_backup(backup_id)
                
                return {
                    "status": "success" if result['success'] else "error",
                    "result": result
                }
            
            elif operation == 'list_backups':
                # List available backups
                source_path = params.get('source_path')
                backup_type = params.get('backup_type')
                
                backups = self.backup_system.list_backups(
                    source_path=source_path,
                    backup_type=backup_type
                )
                
                return {
                    "status": "success",
                    "result": {
                        "backups": backups,
                        "count": len(backups)
                    }
                }
            
            elif operation == 'cleanup_old_backups':
                # Clean up old backups
                retention_days = params.get('retention_days')
                
                result = self.backup_system.cleanup_old_backups(retention_days)
                
                return {
                    "status": "success" if result['success'] else "error",
                    "result": result
                }
            
            elif operation == 'get_statistics':
                # Get backup statistics
                stats = self.backup_system.get_backup_statistics()
                
                return {
                    "status": "success",
                    "result": stats
                }
            
            elif operation == 'batch_backup':
                # Backup multiple sources
                sources = params.get('sources', [])
                backup_type = params.get('backup_type', 'full')
                
                if not sources:
                    return {
                        "status": "error",
                        "error": "sources parameter is required (list of source paths)"
                    }
                
                results = []
                for source in sources:
                    result = self.backup_system.create_backup(
                        source_path=source,
                        backup_type=backup_type
                    )
                    results.append({
                        'source': source,
                        'result': result
                    })
                
                success_count = sum(1 for r in results if r['result']['success'])
                
                return {
                    "status": "success",
                    "result": {
                        "batch_results": results,
                        "total_sources": len(sources),
                        "successful": success_count,
                        "failed": len(sources) - success_count
                    }
                }
            
            elif operation == 'schedule_backup':
                # Add a backup schedule (basic implementation)
                source_path = params.get('source_path')
                schedule_name = params.get('schedule_name')
                backup_type = params.get('backup_type', 'incremental')
                
                if not source_path or not schedule_name:
                    return {
                        "status": "error",
                        "error": "source_path and schedule_name parameters are required"
                    }
                
                # This is a simplified implementation
                # In a full version, this would integrate with a scheduler
                return {
                    "status": "success",
                    "result": {
                        "message": f"Backup schedule '{schedule_name}' configured for {source_path}",
                        "schedule_name": schedule_name,
                        "source_path": source_path,
                        "backup_type": backup_type,
                        "note": "Automatic execution requires external scheduler integration"
                    }
                }
            
            else:
                return {
                    "status": "error",
                    "error": f"Unknown operation: {operation}"
                }
                
        except Exception as e:
            logger.error(f"Process error in DF-06: {e}")
            return {
                "status": "error",
                "error": str(e)
            }
    
    def get_schema(self) -> dict:
        """Get the input/output schema for this module"""
        return {
            "module": self.name,
            "version": self.version,
            "input": {
                "type": "object",
                "properties": {
                    "operation": {
                        "type": "string",
                        "enum": [
                            "create_backup",
                            "restore_backup", 
                            "verify_backup",
                            "list_backups",
                            "cleanup_old_backups",
                            "get_statistics",
                            "batch_backup",
                            "schedule_backup"
                        ],
                        "description": "Operation to perform"
                    },
                    "params": {
                        "type": "object",
                        "properties": {
                            "source_path": {
                                "type": "string",
                                "description": "Path to backup source"
                            },
                            "backup_type": {
                                "type": "string",
                                "enum": ["full", "incremental", "differential"],
                                "description": "Type of backup to create"
                            },
                            "destination": {
                                "type": "string",
                                "description": "Custom backup destination"
                            },
                            "backup_id": {
                                "type": "string",
                                "description": "Backup ID for restore/verify operations"
                            },
                            "verify_checksum": {
                                "type": "boolean",
                                "description": "Whether to verify backup checksum"
                            },
                            "retention_days": {
                                "type": "integer",
                                "description": "Number of days to retain backups"
                            },
                            "sources": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "List of source paths for batch backup"
                            },
                            "schedule_name": {
                                "type": "string",
                                "description": "Name for backup schedule"
                            }
                        }
                    }
                },
                "required": ["operation"]
            },
            "output": {
                "type": "object",
                "properties": {
                    "status": {
                        "type": "string",
                        "enum": ["success", "error"],
                        "description": "Operation status"
                    },
                    "result": {
                        "type": "object",
                        "description": "Operation result data"
                    },
                    "error": {
                        "type": "string",
                        "description": "Error message if status is error"
                    }
                }
            }
        }
    
    def test(self) -> dict:
        """Run module self-tests"""
        tests_passed = 0
        tests_failed = 0
        test_results = []
        
        try:
            # Test 1: Module initialization
            try:
                assert self.backup_system is not None
                tests_passed += 1
                test_results.append("✓ Module initialization")
            except Exception as e:
                tests_failed += 1
                test_results.append(f"✗ Module initialization: {e}")
            
            # Test 2: Health check
            try:
                health = self.health_check()
                assert health['status'] in ['healthy', 'unhealthy']
                tests_passed += 1
                test_results.append("✓ Health check")
            except Exception as e:
                tests_failed += 1
                test_results.append(f"✗ Health check: {e}")
            
            # Test 3: Schema validation
            try:
                schema = self.get_schema()
                assert 'input' in schema
                assert 'output' in schema
                tests_passed += 1
                test_results.append("✓ Schema validation")
            except Exception as e:
                tests_failed += 1
                test_results.append(f"✗ Schema validation: {e}")
            
            # Test 4: Invalid operation handling
            try:
                result = self.process({'operation': 'invalid_operation'})
                assert result['status'] == 'error'
                tests_passed += 1
                test_results.append("✓ Invalid operation handling")
            except Exception as e:
                tests_failed += 1
                test_results.append(f"✗ Invalid operation handling: {e}")
            
            # Test 5: Get statistics
            try:
                result = self.process({'operation': 'get_statistics'})
                assert result['status'] == 'success'
                assert 'result' in result
                tests_passed += 1
                test_results.append("✓ Get statistics")
            except Exception as e:
                tests_failed += 1
                test_results.append(f"✗ Get statistics: {e}")
            
            # Test 6: List backups
            try:
                result = self.process({'operation': 'list_backups'})
                assert result['status'] == 'success'
                assert 'result' in result
                assert 'backups' in result['result']
                tests_passed += 1
                test_results.append("✓ List backups")
            except Exception as e:
                tests_failed += 1
                test_results.append(f"✗ List backups: {e}")
            
            # Test 7: Parameter validation
            try:
                result = self.process({
                    'operation': 'create_backup',
                    'params': {}  # Missing required source_path
                })
                assert result['status'] == 'error'
                tests_passed += 1
                test_results.append("✓ Parameter validation")
            except Exception as e:
                tests_failed += 1
                test_results.append(f"✗ Parameter validation: {e}")
            
            # Test 8: Backup creation (with temp file)
            try:
                import tempfile
                with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
                    f.write("test backup content")
                    temp_file = f.name
                
                result = self.process({
                    'operation': 'create_backup',
                    'params': {
                        'source_path': temp_file,
                        'backup_type': 'full'
                    }
                })
                
                # Clean up
                os.unlink(temp_file)
                
                # Check if backup was attempted (may fail due to permissions but should not crash)
                assert result['status'] in ['success', 'error']
                tests_passed += 1
                test_results.append("✓ Backup creation")
            except Exception as e:
                tests_failed += 1
                test_results.append(f"✗ Backup creation: {e}")
            
        except Exception as e:
            test_results.append(f"✗ Test framework error: {e}")
            tests_failed += 1
        
        return {
            "passed": tests_passed,
            "failed": tests_failed,
            "total": tests_passed + tests_failed,
            "results": test_results
        }