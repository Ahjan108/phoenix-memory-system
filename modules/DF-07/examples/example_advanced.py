#!/usr/bin/env python3
"""
DF-07: Advanced Export Example
Phoenix Memory System - Export System

This example demonstrates advanced export features including:
- Batch export operations
- Export scheduling
- Progress tracking
- Custom templates
- Complex filtering scenarios
"""

import tempfile
import shutil
import sqlite3
import time
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from df_07 import ExportSystem


def create_large_dataset(db_path):
    """Create a larger dataset for advanced export testing"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute("""
        CREATE TABLE sessions (
            id INTEGER PRIMARY KEY,
            session_id TEXT UNIQUE,
            start_time TEXT,
            end_time TEXT,
            participant_count INTEGER,
            session_type TEXT,
            quality_score REAL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE conversations (
            id INTEGER PRIMARY KEY,
            session_id TEXT,
            speaker TEXT,
            message TEXT,
            timestamp TEXT,
            sentiment REAL,
            topic TEXT,
            importance INTEGER
        )
    """)
    
    cursor.execute("""
        CREATE TABLE insights (
            id INTEGER PRIMARY KEY,
            session_id TEXT,
            insight_text TEXT,
            confidence REAL,
            category TEXT,
            generated_at TEXT,
            validated BOOLEAN
        )
    """)
    
    # Generate sample data
    import random
    from datetime import datetime, timedelta
    
    # Sessions data
    session_types = ["meeting", "brainstorm", "review", "planning", "standup"]
    sessions_data = []
    
    for i in range(20):
        session_id = f"session_{i+1:03d}"
        start_time = datetime(2023, 1, 1) + timedelta(days=i, hours=random.randint(9, 17))
        end_time = start_time + timedelta(hours=random.randint(1, 4))
        participant_count = random.randint(2, 8)
        session_type = random.choice(session_types)
        quality_score = round(random.uniform(0.6, 1.0), 2)
        
        sessions_data.append((session_id, start_time.isoformat(), end_time.isoformat(),
                            participant_count, session_type, quality_score))
    
    cursor.executemany("""
        INSERT INTO sessions (session_id, start_time, end_time, participant_count, session_type, quality_score)
        VALUES (?, ?, ?, ?, ?, ?)
    """, sessions_data)
    
    # Conversations data
    speakers = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank"]
    topics = ["architecture", "features", "bugs", "performance", "security", "testing"]
    conversations_data = []
    
    for session in sessions_data:
        session_id = session[0]
        num_messages = random.randint(10, 50)
        
        for j in range(num_messages):
            speaker = random.choice(speakers)
            message = f"Message {j+1} in {session_id} about {random.choice(topics)}"
            timestamp = datetime.fromisoformat(session[1]) + timedelta(minutes=j*2)
            sentiment = round(random.uniform(-1.0, 1.0), 2)
            topic = random.choice(topics)
            importance = random.randint(1, 10)
            
            conversations_data.append((session_id, speaker, message, timestamp.isoformat(),
                                     sentiment, topic, importance))
    
    cursor.executemany("""
        INSERT INTO conversations (session_id, speaker, message, timestamp, sentiment, topic, importance)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, conversations_data)
    
    # Insights data
    categories = ["action_item", "decision", "risk", "opportunity", "feedback"]
    insights_data = []
    
    for session in sessions_data:
        session_id = session[0]
        num_insights = random.randint(2, 8)
        
        for k in range(num_insights):
            insight_text = f"Insight {k+1} for {session_id}: {random.choice(categories)} identified"
            confidence = round(random.uniform(0.5, 0.95), 2)
            category = random.choice(categories)
            generated_at = datetime.fromisoformat(session[2]) + timedelta(hours=1)
            validated = random.choice([True, False])
            
            insights_data.append((session_id, insight_text, confidence, category,
                                generated_at.isoformat(), validated))
    
    cursor.executemany("""
        INSERT INTO insights (session_id, insight_text, confidence, category, generated_at, validated)
        VALUES (?, ?, ?, ?, ?, ?)
    """, insights_data)
    
    conn.commit()
    conn.close()
    
    print(f"Created large dataset with {len(sessions_data)} sessions, {len(conversations_data)} conversations, {len(insights_data)} insights")


def advanced_export_example():
    """Demonstrate advanced export features"""
    print("=== DF-07: Advanced Export Example ===\n")
    
    # Create temporary directory and database
    temp_dir = tempfile.mkdtemp()
    db_path = Path(temp_dir) / "advanced_data.db"
    export_dir = Path(temp_dir) / "exports"
    export_dir.mkdir()
    
    try:
        # Create large dataset
        create_large_dataset(db_path)
        
        print("--- Initializing Advanced Export System ---")
        
        # Initialize export system
        export_system = ExportSystem(db_path=str(db_path))
        export_system.connect_database()
        print("✓ Advanced export system initialized")
        
        print("\n--- Batch Export Operations ---")
        
        # Define multiple export jobs
        export_jobs = [
            {
                "table_name": "sessions",
                "output_path": str(export_dir / "sessions.csv"),
                "format_type": "csv"
            },
            {
                "table_name": "conversations",
                "output_path": str(export_dir / "conversations.json"),
                "format_type": "json",
                "filters": {"importance": {"gt": 7}}
            },
            {
                "table_name": "insights",
                "output_path": str(export_dir / "insights.md"),
                "format_type": "markdown",
                "filters": {"validated": True}
            },
            {
                "table_name": "sessions",
                "output_path": str(export_dir / "high_quality_sessions.txt"),
                "format_type": "txt",
                "filters": {"quality_score": {"gt": 0.8}}
            }
        ]
        
        print(f"Executing {len(export_jobs)} export jobs in batch...")
        
        # Track batch progress
        batch_progress = []
        
        def batch_progress_callback(progress):
            batch_progress.append(progress)
            print(f"  Job {progress['current_job']}/{progress['total_jobs']}: {progress['job_percent']:.1f}%")
        
        # Execute batch export
        start_time = time.time()
        batch_result = export_system.batch_export(export_jobs, progress_callback=batch_progress_callback)
        batch_time = time.time() - start_time
        
        print(f"✓ Batch export completed in {batch_time:.2f} seconds")
        print(f"  Successful jobs: {batch_result['successful_jobs']}")
        print(f"  Failed jobs: {batch_result['failed_jobs']}")
        
        # Show results for each job
        for i, job_result in enumerate(batch_result['results']):
            job_config = job_result['job_config']
            result = job_result['result']
            status = "✓" if result['success'] else "✗"
            
            print(f"  {status} Job {i+1}: {job_config['table_name']} -> {job_config['format_type']}")
            if result['success']:
                print(f"    Records: {result['record_count']}, Size: {result.get('file_size', 'N/A')} bytes")
        
        print("\n--- Advanced Filtering Scenarios ---")
        
        # Complex multi-condition filters
        complex_filters = {
            "sentiment": {"gt": 0.5},           # Positive sentiment
            "importance": {"between": [5, 10]}, # Medium to high importance
            "topic": {"equals": "architecture"} # Specific topic
        }
        
        complex_output = export_dir / "complex_filtered_conversations.json"
        result = export_system.export_data(
            table_name="conversations",
            output_path=str(complex_output),
            format_type="json",
            filters=complex_filters
        )
        
        if result["success"]:
            print("✓ Complex filtering successful")
            print(f"  Filters: sentiment > 0.5, importance 5-10, topic = 'architecture'")
            print(f"  Records: {result['record_count']}")
        
        # Text search across multiple criteria
        search_filters = {
            "insight_text": {"contains": "action"},
            "confidence": {"gt": 0.7}
        }
        
        search_output = export_dir / "action_insights.csv"
        result = export_system.export_data(
            table_name="insights",
            output_path=str(search_output),
            format_type="csv",
            filters=search_filters
        )
        
        if result["success"]:
            print("✓ Text search filtering successful")
            print(f"  Search: 'action' in text, confidence > 0.7")
            print(f"  Records: {result['record_count']}")
        
        print("\n--- Progress Tracking with Large Dataset ---")
        
        # Export large dataset with progress tracking
        progress_data = []
        
        def detailed_progress_callback(progress):
            progress_data.append(progress)
            if len(progress_data) % 5 == 0:  # Show every 5th update
                print(f"    Progress: {progress['percent']:.1f}% ({progress['current']}/{progress['total']})")
        
        large_output = export_dir / "all_conversations.csv"
        print("Exporting all conversations with progress tracking...")
        
        start_time = time.time()
        result = export_system.export_data(
            table_name="conversations",
            output_path=str(large_output),
            format_type="csv",
            progress_callback=detailed_progress_callback
        )
        export_time = time.time() - start_time
        
        if result["success"]:
            print(f"✓ Large export completed in {export_time:.2f} seconds")
            print(f"  Records: {result['record_count']}")
            print(f"  Progress updates: {len(progress_data)}")
            
            if result['record_count'] > 0:
                records_per_second = result['record_count'] / export_time
                print(f"  Performance: {records_per_second:.1f} records/second")
        
        print("\n--- Export Scheduling ---")
        
        # Schedule different types of exports
        schedule_configs = [
            {
                "frequency": "daily",
                "export_config": {
                    "table_name": "sessions",
                    "output_path": str(export_dir / "daily_sessions_{date}.csv"),
                    "format_type": "csv",
                    "filters": {"quality_score": {"gt": 0.7}}
                }
            },
            {
                "frequency": "weekly",
                "export_config": {
                    "table_name": "insights",
                    "output_path": str(export_dir / "weekly_insights_{date}.json"),
                    "format_type": "json",
                    "filters": {"validated": True}
                }
            }
        ]
        
        print("Scheduling export jobs:")
        for i, config in enumerate(schedule_configs, 1):
            result = export_system.schedule_export(config)
            if result["success"]:
                print(f"  ✓ Schedule {i}: {config['frequency']} exports")
                print(f"    Schedule ID: {result['schedule_id']}")
                print(f"    Next run: {result['next_run']}")
            else:
                print(f"  ✗ Schedule {i} failed: {result.get('error', 'Unknown error')}")
        
        print("\n--- Configuration Validation ---")
        
        # Test various export configurations
        test_configs = [
            {
                "name": "Valid Configuration",
                "config": {
                    "table_name": "sessions",
                    "output_path": str(export_dir / "test_valid.csv"),
                    "format_type": "csv"
                }
            },
            {
                "name": "Missing Table Name",
                "config": {
                    "output_path": str(export_dir / "test_invalid.csv"),
                    "format_type": "csv"
                }
            },
            {
                "name": "Unsupported Format",
                "config": {
                    "table_name": "sessions",
                    "output_path": str(export_dir / "test_unsupported.xyz"),
                    "format_type": "unsupported"
                }
            }
        ]
        
        for test in test_configs:
            validation = export_system.validate_export_config(test["config"])
            status = "✓" if validation["valid"] else "✗"
            print(f"  {status} {test['name']}: {validation['valid']}")
            
            if validation["errors"]:
                for error in validation["errors"]:
                    print(f"    Error: {error}")
        
        print("\n--- Export Performance Analysis ---")
        
        # Analyze export performance across formats
        performance_tests = [
            ("CSV", "csv"),
            ("JSON", "json"),
            ("Markdown", "markdown"),
            ("Text", "txt")
        ]
        
        test_table = "conversations"
        performance_results = []
        
        print(f"Performance testing with {test_table} table:")
        
        for format_name, format_type in performance_tests:
            output_file = export_dir / f"perf_test.{format_type}"
            
            start_time = time.time()
            result = export_system.export_data(
                table_name=test_table,
                output_path=str(output_file),
                format_type=format_type
            )
            end_time = time.time()
            
            if result["success"]:
                duration = end_time - start_time
                records_per_sec = result['record_count'] / duration if duration > 0 else 0
                file_size = result.get('file_size', 0)
                
                performance_results.append({
                    "format": format_name,
                    "duration": duration,
                    "records_per_sec": records_per_sec,
                    "file_size": file_size
                })
                
                print(f"  {format_name}: {duration:.3f}s, {records_per_sec:.1f} rec/s, {file_size} bytes")
        
        # Show best performing format
        if performance_results:
            fastest = min(performance_results, key=lambda x: x['duration'])
            smallest = min(performance_results, key=lambda x: x['file_size'])
            
            print(f"\n  Fastest: {fastest['format']} ({fastest['duration']:.3f}s)")
            print(f"  Smallest: {smallest['format']} ({smallest['file_size']} bytes)")
        
        print("\n--- Export History and Statistics ---")
        
        # Get comprehensive export history
        history = export_system.get_export_history()
        
        print(f"Export history summary:")
        print(f"  Total exports: {len(history)}")
        
        # Analyze export patterns
        format_counts = {}
        table_counts = {}
        
        for export_record in history:
            format_type = export_record['format']
            table_name = export_record['table']
            
            format_counts[format_type] = format_counts.get(format_type, 0) + 1
            table_counts[table_name] = table_counts.get(table_name, 0) + 1
        
        print(f"  Format usage:")
        for format_type, count in format_counts.items():
            print(f"    {format_type}: {count} exports")
        
        print(f"  Table usage:")
        for table_name, count in table_counts.items():
            print(f"    {table_name}: {count} exports")
        
        print("\n--- Generated Files Summary ---")
        
        # List all generated export files
        export_files = list(export_dir.glob("*"))
        total_size = sum(f.stat().st_size for f in export_files if f.is_file())
        
        print(f"Generated {len(export_files)} export files:")
        print(f"Total size: {total_size:,} bytes")
        
        # Group by format
        by_format = {}
        for file in export_files:
            if file.is_file():
                ext = file.suffix.lower()
                by_format[ext] = by_format.get(ext, []) + [file]
        
        for ext, files in by_format.items():
            count = len(files)
            size = sum(f.stat().st_size for f in files)
            print(f"  {ext or 'no_ext'}: {count} files, {size:,} bytes")
        
    finally:
        # Clean up
        if hasattr(locals(), 'export_system'):
            export_system.close()
        
        shutil.rmtree(temp_dir)
        print(f"\nCleaned up temporary directory: {temp_dir}")
    
    print("\n=== Advanced Export Example Complete ===")


if __name__ == "__main__":
    advanced_export_example()