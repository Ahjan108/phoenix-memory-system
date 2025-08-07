#!/usr/bin/env python3
"""
IT-02 Example 2: Bulk Data Generation with Specifications
Phoenix Memory System - Test Generator Advanced Usage
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module
import json
import time


def main():
    """Bulk data generation example"""
    print("=== IT-02 Test Generator - Bulk Data Example ===")
    
    # Initialize the test generator
    generator = Module()
    print("✓ Test Generator initialized")
    
    # Define bulk generation specifications
    specifications = {
        'user_data': 50,
        'memory_items': 100,
        'rules': 25,
        'conflicts': 15,
        'patterns': 40,
        'sessions': 60,
        'conversations': 30,
        'code_snippets': 75,
        'documents': 40,
        'analytics': 65
    }
    
    print(f"\n--- Bulk Data Generation ({sum(specifications.values())} records) ---")
    
    # Generate bulk data
    start_time = time.time()
    result = generator.process({
        'operation': 'generate_bulk_data',
        'params': {
            'specifications': specifications
        }
    })
    end_time = time.time()
    
    if result['status'] == 'success':
        total_records = result['total_records']
        generation_time = end_time - start_time
        records_per_second = total_records / generation_time
        
        print(f"✓ Generated {total_records} records in {generation_time:.2f} seconds")
        print(f"  Performance: {records_per_second:.1f} records/second")
        
        # Show breakdown by type
        print("\n--- Generation Breakdown ---")
        for data_type, count in specifications.items():
            if data_type in result['result']:
                actual_count = len(result['result'][data_type])
                print(f"  {data_type}: {actual_count}/{count} records")
        
        # Show sample data from each type
        print("\n--- Sample Data from Each Type ---")
        for data_type, records in result['result'].items():
            if records:
                sample = records[0]
                print(f"  {data_type.upper()}:")
                print(f"    ID: {sample['id']}")
                print(f"    Type: {sample['data_type']}")
                print(f"    Priority: {sample['priority']}")
                print(f"    Tags: {', '.join(sample['tags'][:3])}")
                
                # Show type-specific content
                content = sample['content']
                if data_type == 'user_data':
                    print(f"    Name: {content['name']}")
                    print(f"    Email: {content['email']}")
                elif data_type == 'memory_items':
                    print(f"    Memory Type: {content['memory_type']}")
                    print(f"    Topic: {content['topic']}")
                elif data_type == 'rules':
                    print(f"    Rule Type: {content['rule_type']}")
                    print(f"    Domain: {content['domain']}")
                elif data_type == 'conflicts':
                    print(f"    Conflict Type: {content['conflict_type']}")
                    print(f"    Severity: {content['severity']}")
                elif data_type == 'patterns':
                    print(f"    Pattern Type: {content['pattern_type']}")
                    print(f"    Complexity: {content['complexity']}")
                elif data_type == 'sessions':
                    print(f"    Session Type: {content['session_type']}")
                    print(f"    Duration: {content['duration_minutes']} minutes")
                elif data_type == 'conversations':
                    print(f"    Conversation Type: {content['conversation_type']}")
                    print(f"    Participants: {content['participants_count']}")
                elif data_type == 'code_snippets':
                    print(f"    Language: {content['language']}")
                    print(f"    Complexity: {content['complexity']}")
                elif data_type == 'documents':
                    print(f"    Document Type: {content['document_type']}")
                    print(f"    Format: {content['format']}")
                elif data_type == 'analytics':
                    print(f"    Metric Type: {content['metric_type']}")
                    print(f"    Time Period: {content['time_period']}")
                print()
    
    # Test data quality metrics
    print("--- Data Quality Analysis ---")
    quality_metrics = {}
    
    for data_type, records in result['result'].items():
        if records:
            # Calculate quality metrics
            priorities = [r['priority'] for r in records]
            avg_priority = sum(priorities) / len(priorities)
            
            # Check for required fields
            valid_records = 0
            for record in records:
                if (record['id'] and record['data_type'] and 
                    record['content'] and record['metadata']):
                    valid_records += 1
            
            quality_metrics[data_type] = {
                'total_records': len(records),
                'valid_records': valid_records,
                'validity_rate': valid_records / len(records),
                'avg_priority': avg_priority,
                'unique_tags': len(set(tag for r in records for tag in r['tags']))
            }
    
    # Display quality metrics
    for data_type, metrics in quality_metrics.items():
        print(f"  {data_type.upper()}:")
        print(f"    Total: {metrics['total_records']}")
        print(f"    Valid: {metrics['valid_records']} ({metrics['validity_rate']:.1%})")
        print(f"    Avg Priority: {metrics['avg_priority']:.1f}")
        print(f"    Unique Tags: {metrics['unique_tags']}")
    
    # Test different count ranges
    print("\n--- Performance Testing ---")
    test_counts = [10, 50, 100, 500]
    
    for count in test_counts:
        start_time = time.time()
        result = generator.process({
            'operation': 'generate_test_data',
            'params': {
                'data_type': 'user_data',
                'count': count
            }
        })
        end_time = time.time()
        
        if result['status'] == 'success':
            generation_time = end_time - start_time
            records_per_second = count / generation_time
            print(f"  {count} records: {generation_time:.3f}s ({records_per_second:.1f} records/s)")
    
    # Cleanup
    generator.close()
    print("\n✓ Test Generator closed")


if __name__ == '__main__':
    main()
