#!/usr/bin/env python3
"""
Example: Data Validation Operations
Shows how to use DF-05 for comprehensive data validation
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module

def main():
    """Demonstrate data validation functionality"""
    print("=" * 60)
    print("DF-05 Data Validator - Validation Example")
    print("=" * 60)
    
    # Initialize module
    validator = Module()
    
    # Check health
    health = validator.health_check()
    print(f"Module Health: {health['status']}")
    
    # Test data validation
    test_data = {
        "memory_items": [
            {"id": 1, "content": "Valid memory item", "type": "memory"},
            {"id": 2, "content": "", "type": "memory"},  # Invalid - empty content
            {"id": "invalid", "content": "Valid content", "type": "memory"},  # Invalid - non-numeric ID
        ],
        "rules": [
            {"id": 1, "text": "Valid rule", "category": "test"},
            {"id": 2, "text": "", "category": ""},  # Invalid - empty fields
        ]
    }
    
    # Validate data
    print("\n1. Validating test data...")
    result = validator.process({
        'operation': 'validate_data',
        'params': {'data': test_data}
    })
    print(f"Validation result: {result['status']}")
    if result['status'] == 'success':
        validation_report = result['result']
        print(f"Total issues found: {validation_report['total_issues']}")
        print(f"Auto-fixed issues: {validation_report['auto_fixed']}")
        for issue in validation_report['issues'][:3]:  # Show first 3 issues
            print(f"  - {issue['type']}: {issue['message']}")
    
    # Validate specific schema
    print("\n2. Schema validation...")
    result = validator.process({
        'operation': 'validate_schema',
        'params': {
            'data': {"id": 1, "content": "Test"},
            'schema_type': 'memory_item'
        }
    })
    print(f"Schema validation: {result['status']}")
    
    # Auto-fix data
    print("\n3. Auto-fixing data...")
    result = validator.process({
        'operation': 'auto_fix_data',
        'params': {'data': test_data}
    })
    print(f"Auto-fix result: {result['status']}")
    if result['status'] == 'success':
        print(f"Fixed items: {len(result['result']['fixed_items'])}")
    
    print("\n" + "=" * 60)
    print("Validation example completed successfully!")
    print("=" * 60)

if __name__ == "__main__":
    main()