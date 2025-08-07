#!/usr/bin/env python3
"""
DF-05: Advanced Data Validation Example
Phoenix Memory System - Data Validator

This example demonstrates advanced validation features including:
- Batch validation before insertion
- Complex constraint validation
- Custom validation scenarios
- Performance testing with large datasets
"""

import sqlite3
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
import sys
import random

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from df_05 import DataValidator


def create_advanced_test_database():
    """Create a test database with complex data scenarios"""
    db_path = "test_advanced_validation.db"
    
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
    
    # Create patterns table
    cursor.execute("""
        CREATE TABLE patterns (
            id INTEGER PRIMARY KEY,
            pattern_text TEXT,
            frequency INTEGER,
            confidence REAL,
            context TEXT
        )
    """)
    
    # Generate complex test data
    categories = ["coding", "design", "process", "communication"]
    session_ids = [f"session_{i}" for i in range(1, 11)]
    
    # Insert memory items with various issues
    memory_items = []
    for i in range(50):
        if i % 10 == 0:  # Every 10th item has issues
            content = "" if i % 20 == 0 else "Short"
            timestamp = "invalid_timestamp" if i % 15 == 0 else datetime.now().isoformat()
            session_id = "" if i % 25 == 0 else random.choice(session_ids)
        else:
            content = f"Valid memory item {i} with detailed content"
            timestamp = datetime.now().isoformat()
            session_id = random.choice(session_ids)
        
        tags = json.dumps(["test", f"item_{i}"])
        metadata = json.dumps({"source": "advanced_test", "index": i})
        
        memory_items.append((content, timestamp, session_id, tags, metadata))
    
    for item in memory_items:
        cursor.execute("""
            INSERT INTO memory_items (content, timestamp, session_id, tags, metadata)
            VALUES (?, ?, ?, ?, ?)
        """, item)
    
    # Insert rules with various issues
    rule_texts = [
        "Always write comprehensive tests for new features",
        "Use meaningful variable and function names",
        "Document complex algorithms and business logic",
        "Follow consistent code formatting standards",
        "Implement proper error handling and logging",
        "",  # Empty rule
        "Keep functions small and focused on single responsibility",
        "Use type hints to improve code clarity",
        "Write self-documenting code with clear intent",
        "Regularly refactor code to improve maintainability"
    ]
    
    rules = []
    for i in range(30):
        if i % 5 == 0:  # Every 5th rule has issues
            rule_text = "" if i % 10 == 0 else rule_texts[i % len(rule_texts)]
            category = "" if i % 15 == 0 else random.choice(categories)
            priority = random.randint(15, 20) if i % 20 == 0 else random.randint(1, 10)
            created_at = "" if i % 25 == 0 else datetime.now().isoformat()
        else:
            rule_text = rule_texts[i % len(rule_texts)]
            category = random.choice(categories)
            priority = random.randint(1, 10)
            created_at = datetime.now().isoformat()
        
        tags = json.dumps(["rule", f"priority_{priority}"])
        rules.append((rule_text, category, created_at, priority, tags))
    
    for rule in rules:
        cursor.execute("""
            INSERT INTO rules (rule_text, category, created_at, priority, tags)
            VALUES (?, ?, ?, ?, ?)
        """, rule)
    
    # Insert patterns with various issues
    patterns = []
    for i in range(20):
        if i % 4 == 0:  # Every 4th pattern has issues
            pattern_text = "" if i % 8 == 0 else f"pattern_{i}"
            frequency = 0 if i % 12 == 0 else random.randint(1, 100)
            confidence = random.uniform(1.1, 2.0) if i % 16 == 0 else random.uniform(0.0, 1.0)
        else:
            pattern_text = f"valid_pattern_{i}"
            frequency = random.randint(1, 100)
            confidence = random.uniform(0.0, 1.0)
        
        context = json.dumps({"pattern_id": i, "complexity": random.randint(1, 10)})
        patterns.append((pattern_text, frequency, confidence, context))
    
    for pattern in patterns:
        cursor.execute("""
            INSERT INTO patterns (pattern_text, frequency, confidence, context)
            VALUES (?, ?, ?, ?)
        """, pattern)
    
    conn.commit()
    conn.close()
    
    return db_path


def advanced_validation_example():
    """Demonstrate advanced validation features"""
    print("=== DF-05: Advanced Data Validation Example ===\n")
    
    # Create test database
    db_path = create_advanced_test_database()
    print(f"Created advanced test database: {db_path}")
    
    # Initialize validator
    validator = DataValidator(db_path=db_path)
    validator.connect_database()
    
    print("\n--- Batch Validation Example ---")
    
    # Create batch data with various issues
    batch_data = [
        {
            "content": "Valid batch item 1",
            "timestamp": datetime.now().isoformat(),
            "session_id": "batch_session_1"
        },
        {
            "content": "",  # Empty content
            "timestamp": "invalid_timestamp",
            "session_id": ""  # Empty session_id
        },
        {
            "content": "Valid batch item 3",
            "timestamp": datetime.now().isoformat(),
            "session_id": "batch_session_3"
        },
        {
            "content": "Another valid item",
            # Missing timestamp and session_id
        },
        {
            "content": "x" * 15000,  # Too long content
            "timestamp": datetime.now().isoformat(),
            "session_id": "batch_session_5"
        }
    ]
    
    print("Validating batch data before insertion...")
    batch_result = validator.validate_batch(batch_data, "memory_items")
    
    print(f"Batch validation results:")
    print(f"  Batch size: {batch_result['batch_size']}")
    print(f"  Valid items: {batch_result['valid_items']}")
    print(f"  Invalid items: {batch_result['invalid_items']}")
    print(f"  Fixes applied: {len(batch_result['fixes_applied'])}")
    
    if batch_result['issues']:
        print("  Issues found:")
        for issue in batch_result['issues']:
            print(f"    Item {issue['item_index']}: {issue['issues']}")
    
    if batch_result['fixes_applied']:
        print("  Fixes applied:")
        for fix in batch_result['fixes_applied']:
            print(f"    Item {fix['item_index']}: {fix['fixes']}")
    
    print("\n--- Performance Testing ---")
    
    # Test validation performance with large dataset
    print("Testing validation performance...")
    
    # Validate all tables
    start_time = time.time()
    
    tables = ["memory_items", "rules", "patterns"]
    total_rows = 0
    total_valid = 0
    
    for table in tables:
        data_result = validator.validate_data_integrity(table)
        total_rows += data_result['total_rows']
        total_valid += data_result['valid_rows']
        
        print(f"  {table}: {data_result['valid_rows']}/{data_result['total_rows']} valid")
    
    end_time = time.time()
    validation_time = end_time - start_time
    
    print(f"Performance results:")
    print(f"  Total rows validated: {total_rows}")
    print(f"  Total valid rows: {total_valid}")
    print(f"  Validation time: {validation_time:.3f} seconds")
    print(f"  Rows per second: {total_rows/validation_time:.1f}")
    
    print("\n--- Auto-Fix Performance ---")
    
    # Test auto-fix performance
    start_time = time.time()
    
    total_fixed = 0
    for table in tables:
        fix_result = validator.auto_fix_issues(table)
        total_fixed += fix_result['fixed_rows']
        print(f"  {table}: {fix_result['fixed_rows']} rows fixed")
    
    end_time = time.time()
    fix_time = end_time - start_time
    
    print(f"Auto-fix results:")
    print(f"  Total rows fixed: {total_fixed}")
    print(f"  Fix time: {fix_time:.3f} seconds")
    print(f"  Fixes per second: {total_fixed/fix_time:.1f}")
    
    print("\n--- Comprehensive Report ---")
    
    # Generate comprehensive validation report
    report = validator.generate_validation_report()
    
    print("Validation Report Details:")
    print(f"  Database: {report['database']}")
    print(f"  Timestamp: {report['timestamp']}")
    
    print(f"\nSummary:")
    print(f"  Total tables: {report['summary']['total_tables']}")
    print(f"  Valid tables: {report['summary']['valid_tables']}")
    print(f"  Total rows: {report['summary']['total_rows']}")
    print(f"  Valid rows: {report['summary']['valid_rows']}")
    print(f"  Fixed rows: {report['summary']['fixed_rows']}")
    
    print(f"\nTable Details:")
    for table in tables:
        schema_result = report['schema_validation'].get(table, {})
        data_result = report['data_validation'].get(table, {})
        fix_result = report['fixes_applied'].get(table, {})
        
        schema_status = "✓" if schema_result.get('status') == 'valid' else "✗"
        print(f"  {schema_status} {table}:")
        print(f"    Schema: {schema_result.get('status', 'unknown')}")
        print(f"    Data: {data_result.get('valid_rows', 0)}/{data_result.get('total_rows', 0)} valid")
        print(f"    Fixed: {fix_result.get('fixed_rows', 0)} rows")
    
    print("\n--- Constraint Validation Examples ---")
    
    # Test various constraint validations
    test_constraints = [
        ("String length", "test_string", {"min_length": 5, "max_length": 20}),
        ("Numeric range", 15, {"min": 1, "max": 10}),
        ("ISO timestamp", "2023-01-01T00:00:00", {"format": "iso"}),
        ("Pattern match", "test_123", {"pattern": r"^[a-zA-Z0-9_]+$"}),
        ("Allowed values", "coding", {"allowed_values": ["coding", "design"]}),
    ]
    
    for name, value, constraint in test_constraints:
        result = validator._check_constraint(value, constraint)
        status = "✓" if result else "✗"
        print(f"  {status} {name}: {value} -> {result}")
    
    # Clean up
    validator.close()
    Path(db_path).unlink()
    print(f"\nCleaned up test database: {db_path}")
    
    print("\n=== Advanced Validation Example Complete ===")


if __name__ == "__main__":
    advanced_validation_example()