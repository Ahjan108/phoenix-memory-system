#!/usr/bin/env python3
"""
DF-07: Integration Example
Phoenix Memory System - Export System Integration

This example demonstrates integration with the Phoenix Memory System.
"""

import tempfile
import shutil
import sqlite3
import json
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from df_07 import ExportSystem
from module import Module


def create_phoenix_data(db_path):
    """Create sample Phoenix Memory System data"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create Phoenix Memory System tables
    cursor.execute("""
        CREATE TABLE memory_items (
            id INTEGER PRIMARY KEY,
            content TEXT,
            timestamp TEXT,
            session_id TEXT,
            tags TEXT,
            source_module TEXT
        )
    """)
    
    cursor.execute("""
        CREATE TABLE rules (
            id INTEGER PRIMARY KEY,
            rule_text TEXT,
            category TEXT,
            priority INTEGER,
            created_at TEXT,
            confidence REAL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE patterns (
            id INTEGER PRIMARY KEY,
            pattern_text TEXT,
            frequency INTEGER,
            confidence REAL,
            context TEXT
        )
    """)
    
    # Insert sample Phoenix data
    memory_data = [
        ("Implement user authentication system", "2023-01-01T10:00:00", "session_001", "auth,security", "DF-02"),
        ("Database optimization improved performance", "2023-01-01T11:00:00", "session_001", "database,performance", "DF-01"),
        ("Pattern detected in user behavior", "2023-01-01T12:00:00", "session_002", "pattern,analysis", "AI-02"),
        ("Export functionality completed", "2023-01-01T13:00:00", "session_002", "export,feature", "DF-07"),
        ("Backup system operational", "2023-01-01T14:00:00", "session_003", "backup,system", "DF-06")
    ]
    
    for content, timestamp, session_id, tags, source_module in memory_data:
        cursor.execute("""
            INSERT INTO memory_items (content, timestamp, session_id, tags, source_module)
            VALUES (?, ?, ?, ?, ?)
        """, (content, timestamp, session_id, tags, source_module))
    
    rules_data = [
        ("Always validate user input", "security", 9, "2023-01-01T10:00:00", 0.9),
        ("Use meaningful variable names", "coding", 7, "2023-01-01T11:00:00", 0.8),
        ("Implement proper error handling", "coding", 8, "2023-01-01T12:00:00", 0.85)
    ]
    
    for rule_text, category, priority, created_at, confidence in rules_data:
        cursor.execute("""
            INSERT INTO rules (rule_text, category, priority, created_at, confidence)
            VALUES (?, ?, ?, ?, ?)
        """, (rule_text, category, priority, created_at, confidence))
    
    patterns_data = [
        ("Authentication pattern", 15, 0.85, "User login flows"),
        ("Error handling pattern", 12, 0.78, "Exception management"),
        ("Data validation pattern", 20, 0.92, "Input validation")
    ]
    
    for pattern_text, frequency, confidence, context in patterns_data:
        cursor.execute("""
            INSERT INTO patterns (pattern_text, frequency, confidence, context)
            VALUES (?, ?, ?, ?)
        """, (pattern_text, frequency, confidence, context))
    
    conn.commit()
    conn.close()
    
    print("Created Phoenix Memory System data")


def integration_example():
    """Demonstrate export integration with Phoenix Memory System"""
    print("=== DF-07: Phoenix Integration Example ===\n")
    
    # Create temporary directories
    temp_dir = tempfile.mkdtemp()
    db_path = Path(temp_dir) / "phoenix_memory.db"
    export_dir = Path(temp_dir) / "exports"
    export_dir.mkdir()
    
    try:
        # Create Phoenix Memory System data
        create_phoenix_data(db_path)
        
        print("--- Module Interface Integration ---")
        
        # Create config for module
        config_file = Path(temp_dir) / "config.json"
        config = {"db_path": str(db_path)}
        config_file.write_text(json.dumps(config))
        
        # Test with Module interface
        with Module(config_path=str(config_file)) as module:
            health = module.health_check()
            print(f"Module Health: {health['status']}")
            print(f"Supported Formats: {health.get('supported_formats', [])}")
            
            # Export via module interface
            result = module.process({
                "operation": "export_data",
                "params": {
                    "table_name": "memory_items",
                    "output_path": str(export_dir / "phoenix_memory_items.csv"),
                    "format_type": "csv"
                }
            })
            
            if result["status"] == "success":
                print("✓ Module interface export successful")
                export_result = result["result"]
                print(f"  Records exported: {export_result['record_count']}")
            
            # Get supported formats via module
            formats_result = module.process({
                "operation": "get_supported_formats",
                "params": {}
            })
            
            if formats_result["status"] == "success":
                formats = formats_result["result"]
                print(f"  Available formats: {', '.join(formats)}")
        
        print("\n--- Direct Integration ---")
        
        # Direct export system integration
        export_system = ExportSystem(db_path=str(db_path))
        export_system.connect_database()
        
        # Export Phoenix system data by source module
        print("Exporting data by source module:")
        
        # Get unique source modules
        cursor = export_system.connection.cursor()
        cursor.execute("SELECT DISTINCT source_module FROM memory_items WHERE source_module IS NOT NULL")
        source_modules = [row[0] for row in cursor.fetchall()]
        
        for source_module in source_modules:
            output_file = export_dir / f"{source_module.lower()}_data.json"
            filters = {"source_module": source_module}
            
            result = export_system.export_data(
                table_name="memory_items",
                output_path=str(output_file),
                format_type="json",
                filters=filters
            )
            
            if result["success"]:
                print(f"  ✓ {source_module}: {result['record_count']} records")
            else:
                print(f"  ✗ {source_module}: Export failed")
        
        print("\n--- Phoenix System Reports ---")
        
        # Generate comprehensive Phoenix system reports
        reports = [
            {
                "name": "High Priority Rules",
                "table": "rules",
                "filters": {"priority": {"gt": 7}},
                "format": "markdown",
                "filename": "high_priority_rules.md"
            },
            {
                "name": "High Confidence Patterns",
                "table": "patterns", 
                "filters": {"confidence": {"gt": 0.8}},
                "format": "csv",
                "filename": "high_confidence_patterns.csv"
            },
            {
                "name": "Recent Memory Items",
                "table": "memory_items",
                "filters": {"timestamp": {"contains": "2023-01-01"}},
                "format": "json",
                "filename": "recent_memory_items.json"
            }
        ]
        
        print("Generating Phoenix system reports:")
        for report in reports:
            output_file = export_dir / report["filename"]
            
            result = export_system.export_data(
                table_name=report["table"],
                output_path=str(output_file),
                format_type=report["format"],
                filters=report["filters"]
            )
            
            if result["success"]:
                print(f"  ✓ {report['name']}: {result['record_count']} records")
            else:
                print(f"  ✗ {report['name']}: Failed")
        
        print("\n--- Phoenix Data Analytics Export ---")
        
        # Export data for analytics
        analytics_exports = [
            {
                "table_name": "memory_items",
                "output_path": str(export_dir / "analytics_memory.csv"),
                "format_type": "csv"
            },
            {
                "table_name": "rules",
                "output_path": str(export_dir / "analytics_rules.csv"),
                "format_type": "csv"
            },
            {
                "table_name": "patterns",
                "output_path": str(export_dir / "analytics_patterns.csv"),
                "format_type": "csv"
            }
        ]
        
        batch_result = export_system.batch_export(analytics_exports)
        
        if batch_result["success"]:
            print(f"✓ Analytics export batch completed")
            print(f"  Successful: {batch_result['successful_jobs']}")
            print(f"  Failed: {batch_result['failed_jobs']}")
        
        print("\n--- Phoenix System Backup Export ---")
        
        # Full system backup export
        backup_timestamp = "2023-01-01"
        backup_exports = []
        
        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        for table in tables:
            backup_exports.append({
                "table_name": table,
                "output_path": str(export_dir / f"backup_{table}_{backup_timestamp}.json"),
                "format_type": "json"
            })
        
        print(f"Creating full system backup ({len(backup_exports)} tables):")
        backup_result = export_system.batch_export(backup_exports)
        
        if backup_result["success"]:
            print(f"✓ System backup completed")
            total_records = sum(r["result"]["record_count"] for r in backup_result["results"] if r["result"]["success"])
            print(f"  Total records backed up: {total_records}")
        
        print("\n--- Integration Summary ---")
        
        # Get export history
        history = export_system.get_export_history()
        print(f"Total exports performed: {len(history)}")
        
        # Summarize by table
        table_summary = {}
        for export_record in history:
            table = export_record["table"]
            if table not in table_summary:
                table_summary[table] = {"count": 0, "records": 0}
            table_summary[table]["count"] += 1
            table_summary[table]["records"] += export_record["record_count"]
        
        print("Export summary by table:")
        for table, stats in table_summary.items():
            print(f"  {table}: {stats['count']} exports, {stats['records']} total records")
        
        print("\n--- Generated Files ---")
        
        # List generated files
        export_files = list(export_dir.glob("*"))
        print(f"Generated {len(export_files)} export files:")
        
        for file in export_files:
            if file.is_file():
                size = file.stat().st_size
                print(f"  • {file.name} ({size} bytes)")
        
        # Calculate total export size
        total_size = sum(f.stat().st_size for f in export_files if f.is_file())
        print(f"\nTotal export size: {total_size:,} bytes")
        
        export_system.close()
    
    finally:
        # Clean up
        shutil.rmtree(temp_dir)
        print(f"\nCleaned up: {temp_dir}")
    
    print("\n=== Integration Example Complete ===")


if __name__ == "__main__":
    integration_example()