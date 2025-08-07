#!/usr/bin/env python3
"""
DF-05: Basic Data Validation Example
Phoenix Memory System - Data Validator

This example demonstrates basic data validation operations including:
- Schema validation
- Data integrity checks
- Auto-fix capabilities
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from df_05 import DataValidator


def create_test_database():
    """Create a test database with sample data"""
    db_path = "test_validation.db"
    
    # Remove existing database
    if Path(db_path).exists():
        Path(db_path).unlink()
    
    # Create database and tables
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create memory_items table
    cursor.execute("""
        CREATE TABLE memory_items (
            id INTEGER PRIMARY KEY,
            content TEXT,
            timestamp TEXT,
            session_id TEXT,
            tags TEXT,
            metadata TEXT
        )
    """)
    
    # Create rules table
    cursor.execute("""
        CREATE TABLE rules (
            id INTEGER PRIMARY KEY,
            rule_text TEXT,
            category TEXT,
            created_at TEXT,
            priority INTEGER,
            tags TEXT
        )
    """)
    
    # Insert sample data with some issues
    sample_memory_items = [
        ("Valid memory item", datetime.now().isoformat(), "session_1", 
         json.dumps(["coding", "python"]), json.dumps({"source": "test"})),
        ("", "invalid_timestamp", "", "", ""),  # Invalid data
        ("Another valid item", datetime.now().isoformat(), "session_2",
         json.dumps(["design"]), json.dumps({"source": "example"}))
    ]
    
    for item in sample_memory_items:
        cursor.execute("""
            INSERT INTO memory_items (content, timestamp, session_id, tags, metadata)
            VALUES (?, ?, ?, ?, ?)
        """, item)
    
    # Insert sample rules with issues
    sample_rules = [
        ("Always write tests for new code", "coding", datetime.now().isoformat(), 8,
         json.dumps(["testing", "quality"])),
        ("", "", "", 15, ""),  # Invalid rule
        ("Use meaningful variable names", "coding", datetime.now().isoformat(), 7,
         json.dumps(["naming", "clarity"]))
    ]
    
    for rule in sample_rules:
        cursor.execute("""
            INSERT INTO rules (rule_text, category, created_at, priority, tags)
            VALUES (?, ?, ?, ?, ?)
        """, rule)
    
    conn.commit()
    conn.close()
    
    return db_path


def basic_validation_example():
    """Demonstrate basic validation operations"""
    print("=== DF-05: Basic Data Validation Example ===\n")
    
    # Create test database
    db_path = create_test_database()
    print(f"Created test database: {db_path}")
    
    # Initialize validator
    validator = DataValidator(db_path=db_path)
    print("Initialized DataValidator")
    
    # Test database connection
    if validator.connect_database():
        print("✓ Database connection successful")
    else:
        print("✗ Database connection failed")
        return
    
    print("\n--- Schema Validation ---")
    
    # Validate memory_items table schema
    schema_result = validator.validate_table_schema("memory_items")
    print(f"Memory items schema: {schema_result['status']}")
    if schema_result['status'] == 'valid':
        print(f"  ✓ Column count: {schema_result['column_count']}")
    else:
        print(f"  ✗ Issues: {schema_result['missing_columns']}")
    
    # Validate rules table schema
    schema_result = validator.validate_table_schema("rules")
    print(f"Rules schema: {schema_result['status']}")
    if schema_result['status'] == 'valid':
        print(f"  ✓ Column count: {schema_result['column_count']}")
    else:
        print(f"  ✗ Issues: {schema_result['missing_columns']}")
    
    print("\n--- Data Integrity Validation ---")
    
    # Validate memory_items data integrity
    data_result = validator.validate_data_integrity("memory_items")
    print(f"Memory items data integrity:")
    print(f"  Total rows: {data_result['total_rows']}")
    print(f"  Valid rows: {data_result['valid_rows']}")
    print(f"  Invalid rows: {data_result['invalid_rows']}")
    
    if data_result['issues']:
        print("  Issues found:")
        for issue in data_result['issues'][:3]:  # Show first 3 issues
            print(f"    Row {issue['row_id']}: {issue['issues']}")
    
    # Validate rules data integrity
    data_result = validator.validate_data_integrity("rules")
    print(f"\nRules data integrity:")
    print(f"  Total rows: {data_result['total_rows']}")
    print(f"  Valid rows: {data_result['valid_rows']}")
    print(f"  Invalid rows: {data_result['invalid_rows']}")
    
    print("\n--- Auto-Fix Issues ---")
    
    # Auto-fix memory_items issues
    fix_result = validator.auto_fix_issues("memory_items")
    print(f"Memory items auto-fix:")
    print(f"  Total rows: {fix_result['total_rows']}")
    print(f"  Fixed rows: {fix_result['fixed_rows']}")
    print(f"  Unfixable rows: {fix_result['unfixable_rows']}")
    
    # Auto-fix rules issues
    fix_result = validator.auto_fix_issues("rules")
    print(f"\nRules auto-fix:")
    print(f"  Total rows: {fix_result['total_rows']}")
    print(f"  Fixed rows: {fix_result['fixed_rows']}")
    print(f"  Unfixable rows: {fix_result['unfixable_rows']}")
    
    print("\n--- Validation Report ---")
    
    # Generate comprehensive report
    report = validator.generate_validation_report()
    print(f"Validation Report Summary:")
    print(f"  Database: {report['database']}")
    print(f"  Total tables: {report['summary']['total_tables']}")
    print(f"  Valid tables: {report['summary']['valid_tables']}")
    print(f"  Total rows: {report['summary']['total_rows']}")
    print(f"  Valid rows: {report['summary']['valid_rows']}")
    print(f"  Fixed rows: {report['summary']['fixed_rows']}")
    
    # Show table-specific results
    print(f"\nTable Results:")
    for table, schema_result in report['schema_validation'].items():
        status = "✓" if schema_result['status'] == 'valid' else "✗"
        print(f"  {status} {table}: {schema_result['status']}")
    
    # Clean up
    validator.close()
    Path(db_path).unlink()
    print(f"\nCleaned up test database: {db_path}")
    
    print("\n=== Basic Validation Example Complete ===")


if __name__ == "__main__":
    basic_validation_example()