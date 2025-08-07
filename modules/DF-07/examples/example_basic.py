#!/usr/bin/env python3
"""
Example: Basic Export Operations
Shows how to use DF-07 for basic data export operations
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module

def main():
    """Demonstrate basic export functionality"""
    print("=" * 60)
    print("DF-07 Export System - Basic Operations Example")
    print("=" * 60)
    
    # Initialize module
    export_module = Module()
    
    # Check health
    health = export_module.health_check()
    print(f"Module Health: {health['status']}")
    print(f"Supported formats: {', '.join(health['supported_formats'])}")
    
    # 1. List available tables
    print("\n1. Listing available tables...")
    result = export_module.process({'operation': 'list_tables'})
    
    if result['status'] == 'success':
        tables = result['data']['tables']
        print(f"Found {len(tables)} table(s):")
        for table in tables:
            print(f"  - {table}")
        
        if not tables:
            print("No tables found for export.")
            return
        
        # Use first table for examples
        test_table = tables[0]
        print(f"\nUsing table '{test_table}' for examples...")
    else:
        print(f"Failed to list tables: {result['message']}")
        return
    
    # 2. Get table schema
    print(f"\n2. Getting schema for table '{test_table}'...")
    result = export_module.process({
        'operation': 'get_table_schema',
        'params': {'table_name': test_table}
    })
    
    if result['status'] == 'success':
        schema = result['data']
        print(f"Table: {schema['table_name']}")
        print(f"Rows: {schema['row_count']}")
        print("Columns:")
        for col in schema['columns'][:5]:  # Show first 5 columns
            print(f"  - {col['name']} ({col['type']}) {'PRIMARY KEY' if col['primary_key'] else ''}")
    
    # 3. Export to JSON
    print(f"\n3. Exporting '{test_table}' to JSON...")
    result = export_module.process({
        'operation': 'export_table',
        'params': {
            'table_name': test_table,
            'format': 'json',
            'output_path': f'./exports/{test_table}_basic.json',
            'include_metadata': True
        }
    })
    
    if result['status'] == 'success':
        export_data = result['data']
        print(f"✓ JSON export completed")
        print(f"  Export ID: {export_data['export_id']}")
        print(f"  Records: {export_data['record_count']}")
        print(f"  File size: {export_data['file_size']:,} bytes")
        print(f"  Output: {export_data['output_path']}")
    
    # 4. Export to CSV
    print(f"\n4. Exporting '{test_table}' to CSV...")
    result = export_module.process({
        'operation': 'export_table',
        'params': {
            'table_name': test_table,
            'format': 'csv',
            'output_path': f'./exports/{test_table}_basic.csv'
        }
    })
    
    if result['status'] == 'success':
        export_data = result['data']
        print(f"✓ CSV export completed: {export_data['record_count']} records")
    
    # 5. Export to XML with compression
    print(f"\n5. Exporting '{test_table}' to compressed XML...")
    result = export_module.process({
        'operation': 'export_table',
        'params': {
            'table_name': test_table,
            'format': 'xml',
            'output_path': f'./exports/{test_table}_compressed.xml',
            'compress': True,
            'include_metadata': True
        }
    })
    
    if result['status'] == 'success':
        export_data = result['data']
        print(f"✓ Compressed XML export completed")
        print(f"  Output: {export_data['output_path']}")
        print(f"  File size: {export_data['file_size']:,} bytes")
    
    # 6. Get export statistics
    print(f"\n6. Export statistics...")
    result = export_module.process({'operation': 'get_statistics'})
    
    if result['status'] == 'success':
        stats = result['data']
        print(f"Total exports: {stats['total_exports']}")
        print(f"Successful: {stats['successful_exports']}")
        print(f"Success rate: {stats['success_rate']:.1f}%")
        print(f"Records exported: {stats['total_records_exported']}")
    
    print("\n" + "=" * 60)
    print("Basic export operations completed successfully!")
    print("Check the ./exports/ directory for generated files.")
    print("=" * 60)

if __name__ == "__main__":
    main()