#!/usr/bin/env python3
"""
Example: Batch Data Validation
Shows how to validate large datasets efficiently
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module
import json

def main():
    """Demonstrate batch validation functionality"""
    print("=" * 60)
    print("DF-05 Data Validator - Batch Validation Example")
    print("=" * 60)
    
    # Initialize module
    validator = Module()
    
    # Generate test dataset
    print("1. Generating test dataset...")
    large_dataset = {
        "memory_items": [],
        "rules": [],
        "sessions": []
    }
    
    # Add valid and invalid items
    for i in range(100):
        large_dataset["memory_items"].append({
            "id": i,
            "content": f"Memory item {i}" if i % 10 != 0 else "",  # Every 10th is invalid
            "type": "memory",
            "source": "test"
        })
    
    for i in range(50):
        large_dataset["rules"].append({
            "id": i,
            "text": f"Rule {i}" if i % 5 != 0 else None,  # Every 5th is invalid
            "category": "test"
        })
    
    print(f"Generated {len(large_dataset['memory_items'])} memory items")
    print(f"Generated {len(large_dataset['rules'])} rules")
    
    # Batch validation
    print("\n2. Running batch validation...")
    result = validator.process({
        'operation': 'validate_batch',
        'params': {
            'data': large_dataset,
            'batch_size': 20
        }
    })
    
    if result['status'] == 'success':
        batch_report = result['result']
        print(f"Processed {batch_report['total_processed']} items")
        print(f"Found {batch_report['total_issues']} issues")
        print(f"Processing time: {batch_report['processing_time']:.2f}s")
        
        # Show issue breakdown
        issue_types = {}
        for issue in batch_report['issues']:
            issue_type = issue['type']
            issue_types[issue_type] = issue_types.get(issue_type, 0) + 1
        
        print("\nIssue breakdown:")
        for issue_type, count in issue_types.items():
            print(f"  {issue_type}: {count}")
    
    # Performance validation
    print("\n3. Performance validation...")
    result = validator.process({
        'operation': 'validate_performance',
        'params': {
            'data': large_dataset,
            'performance_threshold': 1.0  # 1 second max
        }
    })
    
    if result['status'] == 'success':
        perf_report = result['result']
        print(f"Validation completed in: {perf_report['execution_time']:.3f}s")
        print(f"Performance status: {perf_report['performance_status']}")
        print(f"Items per second: {perf_report['items_per_second']:.0f}")
    
    print("\n" + "=" * 60)
    print("Batch validation example completed!")
    print("=" * 60)

if __name__ == "__main__":
    main()