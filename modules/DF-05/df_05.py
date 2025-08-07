#!/usr/bin/env python3
"""
DF-05: Data Validator
Phoenix Memory System - Data Validation and Integrity

This module provides comprehensive data validation capabilities including:
- Schema validation
- Data integrity checks
- Auto-fix common issues
- Validation reports
- Batch validation support
"""

import json
import logging
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataValidator:
    """Comprehensive data validator for Phoenix Memory System"""
    
    def __init__(self, db_path: str = "phoenix_memory.db"):
        """Initialize the data validator"""
        self.db_path = db_path
        self.connection = None
        self.validation_schema = self._load_validation_schema()
        self.fixable_issues = self._load_fixable_issues()
        self.validation_stats = {
            "total_items": 0,
            "valid_items": 0,
            "invalid_items": 0,
            "fixed_items": 0,
            "unfixable_items": 0
        }
        
    def _load_validation_schema(self) -> Dict[str, Any]:
        """Load the validation schema for different data types"""
        return {
            "memory_items": {
                "required_fields": ["content", "timestamp", "session_id"],
                "field_types": {
                    "content": str,
                    "timestamp": str,
                    "session_id": str,
                    "tags": list,
                    "metadata": dict
                },
                "constraints": {
                    "content": {"min_length": 1, "max_length": 10000},
                    "timestamp": {"format": "iso"},
                    "session_id": {"pattern": r"^[a-zA-Z0-9_-]+$"}
                }
            },
            "rules": {
                "required_fields": ["rule_text", "category", "created_at"],
                "field_types": {
                    "rule_text": str,
                    "category": str,
                    "created_at": str,
                    "priority": int,
                    "tags": list
                },
                "constraints": {
                    "rule_text": {"min_length": 5, "max_length": 5000},
                    "category": {"allowed_values": ["coding", "design", "process", "communication"]},
                    "priority": {"min": 1, "max": 10}
                }
            },
            "patterns": {
                "required_fields": ["pattern_text", "frequency", "confidence"],
                "field_types": {
                    "pattern_text": str,
                    "frequency": int,
                    "confidence": float,
                    "context": dict
                },
                "constraints": {
                    "pattern_text": {"min_length": 3, "max_length": 1000},
                    "frequency": {"min": 1},
                    "confidence": {"min": 0.0, "max": 1.0}
                }
            }
        }
    
    def _load_fixable_issues(self) -> Dict[str, List[str]]:
        """Load patterns for issues that can be automatically fixed"""
        return {
            "memory_items": [
                "missing_timestamp",
                "invalid_timestamp_format",
                "empty_content",
                "missing_session_id",
                "invalid_tags_format"
            ],
            "rules": [
                "missing_category",
                "invalid_priority",
                "missing_created_at",
                "empty_rule_text"
            ],
            "patterns": [
                "invalid_confidence_range",
                "missing_frequency",
                "invalid_pattern_text"
            ]
        }
    
    def connect_database(self) -> bool:
        """Connect to the database"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            logger.info(f"Connected to database: {self.db_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            return False
    
    def validate_table_schema(self, table_name: str) -> Dict[str, Any]:
        """Validate the schema of a specific table"""
        if not self.connection:
            if not self.connect_database():
                return {"status": "error", "message": "Database connection failed"}
        
        try:
            cursor = self.connection.cursor()
            
            # Get table schema
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            
            if not columns:
                return {"status": "error", "message": f"Table {table_name} does not exist"}
            
            # Validate against expected schema
            expected_schema = self.validation_schema.get(table_name, {})
            validation_result = {
                "table": table_name,
                "status": "valid",
                "issues": [],
                "column_count": len(columns),
                "expected_columns": len(expected_schema.get("required_fields", [])),
                "missing_columns": [],
                "extra_columns": []
            }
            
            # Check for required columns
            required_fields = expected_schema.get("required_fields", [])
            actual_columns = [col[1] for col in columns]
            
            for field in required_fields:
                if field not in actual_columns:
                    validation_result["missing_columns"].append(field)
                    validation_result["status"] = "invalid"
            
            for col in actual_columns:
                if col not in required_fields and col not in ["id", "created_at", "updated_at"]:
                    validation_result["extra_columns"].append(col)
            
            return validation_result
            
        except Exception as e:
            logger.error(f"Schema validation failed for {table_name}: {e}")
            return {"status": "error", "message": str(e)}
    
    def validate_data_integrity(self, table_name: str) -> Dict[str, Any]:
        """Validate data integrity for a specific table"""
        if not self.connection:
            if not self.connect_database():
                return {"status": "error", "message": "Database connection failed"}
        
        try:
            cursor = self.connection.cursor()
            cursor.execute(f"SELECT * FROM {table_name}")
            rows = cursor.fetchall()
            
            validation_result = {
                "table": table_name,
                "total_rows": len(rows),
                "valid_rows": 0,
                "invalid_rows": 0,
                "issues": []
            }
            
            schema = self.validation_schema.get(table_name, {})
            required_fields = schema.get("required_fields", [])
            field_types = schema.get("field_types", {})
            constraints = schema.get("constraints", {})
            
            for i, row in enumerate(rows):
                row_dict = dict(row)
                row_issues = []
                
                # Check required fields
                for field in required_fields:
                    if field not in row_dict or row_dict[field] is None:
                        row_issues.append(f"Missing required field: {field}")
                
                # Check field types
                for field, expected_type in field_types.items():
                    if field in row_dict and row_dict[field] is not None:
                        if not isinstance(row_dict[field], expected_type):
                            row_issues.append(f"Invalid type for {field}: expected {expected_type.__name__}")
                
                # Check constraints
                for field, constraint in constraints.items():
                    if field in row_dict and row_dict[field] is not None:
                        if not self._check_constraint(row_dict[field], constraint):
                            row_issues.append(f"Constraint violation for {field}")
                
                if row_issues:
                    validation_result["invalid_rows"] += 1
                    validation_result["issues"].append({
                        "row_id": i,
                        "issues": row_issues
                    })
                else:
                    validation_result["valid_rows"] += 1
            
            return validation_result
            
        except Exception as e:
            logger.error(f"Data integrity validation failed for {table_name}: {e}")
            return {"status": "error", "message": str(e)}
    
    def _check_constraint(self, value: Any, constraint: Dict[str, Any]) -> bool:
        """Check if a value meets the specified constraint"""
        try:
            if "min_length" in constraint:
                if len(str(value)) < constraint["min_length"]:
                    return False
            
            if "max_length" in constraint:
                if len(str(value)) > constraint["max_length"]:
                    return False
            
            if "min" in constraint:
                if value < constraint["min"]:
                    return False
            
            if "max" in constraint:
                if value > constraint["max"]:
                    return False
            
            if "format" in constraint:
                if constraint["format"] == "iso":
                    try:
                        datetime.fromisoformat(str(value))
                    except ValueError:
                        return False
            
            if "pattern" in constraint:
                if not re.match(constraint["pattern"], str(value)):
                    return False
            
            if "allowed_values" in constraint:
                if value not in constraint["allowed_values"]:
                    return False
            
            return True
        except Exception:
            return False
    
    def auto_fix_issues(self, table_name: str) -> Dict[str, Any]:
        """Automatically fix common issues in the data"""
        if not self.connection:
            if not self.connect_database():
                return {"status": "error", "message": "Database connection failed"}
        
        try:
            cursor = self.connection.cursor()
            cursor.execute(f"SELECT * FROM {table_name}")
            rows = cursor.fetchall()
            
            fix_result = {
                "table": table_name,
                "total_rows": len(rows),
                "fixed_rows": 0,
                "unfixable_rows": 0,
                "fixes_applied": []
            }
            
            for i, row in enumerate(rows):
                row_dict = dict(row)
                row_fixes = []
                
                # Apply fixes based on table type
                if table_name == "memory_items":
                    row_fixes.extend(self._fix_memory_item(row_dict))
                elif table_name == "rules":
                    row_fixes.extend(self._fix_rule(row_dict))
                elif table_name == "patterns":
                    row_fixes.extend(self._fix_pattern(row_dict))
                
                if row_fixes:
                    # Apply fixes to database
                    set_clause = ", ".join([f"{k} = ?" for k in row_fixes.keys()])
                    values = list(row_fixes.values()) + [row_dict["id"]]
                    
                    cursor.execute(f"UPDATE {table_name} SET {set_clause} WHERE id = ?", values)
                    fix_result["fixed_rows"] += 1
                    fix_result["fixes_applied"].append({
                        "row_id": i,
                        "fixes": row_fixes
                    })
                else:
                    fix_result["unfixable_rows"] += 1
            
            self.connection.commit()
            return fix_result
            
        except Exception as e:
            logger.error(f"Auto-fix failed for {table_name}: {e}")
            return {"status": "error", "message": str(e)}
    
    def _fix_memory_item(self, row_dict: Dict[str, Any]) -> Dict[str, Any]:
        """Fix common issues in memory items"""
        fixes = {}
        
        # Fix missing timestamp
        if not row_dict.get("timestamp"):
            fixes["timestamp"] = datetime.now().isoformat()
        
        # Fix invalid timestamp format
        if row_dict.get("timestamp"):
            try:
                datetime.fromisoformat(row_dict["timestamp"])
            except ValueError:
                fixes["timestamp"] = datetime.now().isoformat()
        
        # Fix empty content
        if not row_dict.get("content") or row_dict["content"].strip() == "":
            fixes["content"] = "[EMPTY_CONTENT]"
        
        # Fix missing session_id
        if not row_dict.get("session_id"):
            fixes["session_id"] = "unknown_session"
        
        # Fix invalid tags format
        if row_dict.get("tags") and not isinstance(row_dict["tags"], list):
            try:
                if isinstance(row_dict["tags"], str):
                    fixes["tags"] = json.loads(row_dict["tags"])
                else:
                    fixes["tags"] = []
            except json.JSONDecodeError:
                fixes["tags"] = []
        
        return fixes
    
    def _fix_rule(self, row_dict: Dict[str, Any]) -> Dict[str, Any]:
        """Fix common issues in rules"""
        fixes = {}
        
        # Fix missing category
        if not row_dict.get("category"):
            fixes["category"] = "general"
        
        # Fix invalid priority
        if row_dict.get("priority"):
            try:
                priority = int(row_dict["priority"])
                if priority < 1 or priority > 10:
                    fixes["priority"] = 5
            except (ValueError, TypeError):
                fixes["priority"] = 5
        
        # Fix missing created_at
        if not row_dict.get("created_at"):
            fixes["created_at"] = datetime.now().isoformat()
        
        # Fix empty rule_text
        if not row_dict.get("rule_text") or row_dict["rule_text"].strip() == "":
            fixes["rule_text"] = "[EMPTY_RULE]"
        
        return fixes
    
    def _fix_pattern(self, row_dict: Dict[str, Any]) -> Dict[str, Any]:
        """Fix common issues in patterns"""
        fixes = {}
        
        # Fix invalid confidence range
        if row_dict.get("confidence") is not None:
            try:
                confidence = float(row_dict["confidence"])
                if confidence < 0.0 or confidence > 1.0:
                    fixes["confidence"] = max(0.0, min(1.0, confidence))
            except (ValueError, TypeError):
                fixes["confidence"] = 0.5
        
        # Fix missing frequency
        if not row_dict.get("frequency"):
            fixes["frequency"] = 1
        
        # Fix invalid pattern_text
        if not row_dict.get("pattern_text") or len(row_dict["pattern_text"]) < 3:
            fixes["pattern_text"] = "[INVALID_PATTERN]"
        
        return fixes
    
    def generate_validation_report(self) -> Dict[str, Any]:
        """Generate a comprehensive validation report"""
        if not self.connection:
            if not self.connect_database():
                return {"status": "error", "message": "Database connection failed"}
        
        try:
            report = {
                "timestamp": datetime.now().isoformat(),
                "database": self.db_path,
                "schema_validation": {},
                "data_validation": {},
                "fixes_applied": {},
                "summary": {
                    "total_tables": 0,
                    "valid_tables": 0,
                    "total_rows": 0,
                    "valid_rows": 0,
                    "fixed_rows": 0
                }
            }
            
            # Get all tables
            cursor = self.connection.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            for table in tables:
                # Schema validation
                schema_result = self.validate_table_schema(table)
                report["schema_validation"][table] = schema_result
                
                if schema_result.get("status") == "valid":
                    report["summary"]["valid_tables"] += 1
                
                # Data validation
                data_result = self.validate_data_integrity(table)
                report["data_validation"][table] = data_result
                
                if "total_rows" in data_result:
                    report["summary"]["total_rows"] += data_result["total_rows"]
                    report["summary"]["valid_rows"] += data_result["valid_rows"]
                
                # Auto-fix issues
                fix_result = self.auto_fix_issues(table)
                report["fixes_applied"][table] = fix_result
                
                if "fixed_rows" in fix_result:
                    report["summary"]["fixed_rows"] += fix_result["fixed_rows"]
                
                report["summary"]["total_tables"] += 1
            
            return report
            
        except Exception as e:
            logger.error(f"Report generation failed: {e}")
            return {"status": "error", "message": str(e)}
    
    def validate_batch(self, data_batch: List[Dict[str, Any]], table_name: str) -> Dict[str, Any]:
        """Validate a batch of data before insertion"""
        validation_result = {
            "batch_size": len(data_batch),
            "valid_items": 0,
            "invalid_items": 0,
            "issues": [],
            "fixes_applied": []
        }
        
        schema = self.validation_schema.get(table_name, {})
        
        for i, item in enumerate(data_batch):
            item_issues = []
            item_fixes = {}
            
            # Validate required fields
            required_fields = schema.get("required_fields", [])
            for field in required_fields:
                if field not in item or item[field] is None:
                    item_issues.append(f"Missing required field: {field}")
                    # Auto-fix if possible
                    if field == "timestamp":
                        item_fixes[field] = datetime.now().isoformat()
                    elif field == "session_id":
                        item_fixes[field] = "batch_session"
                    elif field == "created_at":
                        item_fixes[field] = datetime.now().isoformat()
            
            # Validate field types and constraints
            field_types = schema.get("field_types", {})
            constraints = schema.get("constraints", {})
            
            for field, expected_type in field_types.items():
                if field in item and item[field] is not None:
                    if not isinstance(item[field], expected_type):
                        item_issues.append(f"Invalid type for {field}")
                        # Try to fix type issues
                        try:
                            if expected_type == int:
                                item_fixes[field] = int(item[field])
                            elif expected_type == float:
                                item_fixes[field] = float(item[field])
                            elif expected_type == list and isinstance(item[field], str):
                                item_fixes[field] = json.loads(item[field])
                        except (ValueError, json.JSONDecodeError):
                            pass
            
            if item_issues:
                validation_result["invalid_items"] += 1
                validation_result["issues"].append({
                    "item_index": i,
                    "issues": item_issues
                })
            else:
                validation_result["valid_items"] += 1
            
            if item_fixes:
                validation_result["fixes_applied"].append({
                    "item_index": i,
                    "fixes": item_fixes
                })
        
        return validation_result
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")
    
    def __enter__(self):
        """Context manager entry"""
        self.connect_database()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close() 