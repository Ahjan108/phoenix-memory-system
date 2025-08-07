#!/usr/bin/env python3
"""
IT-02 Example 1: Basic Test Data Generation
Phoenix Memory System - Test Generator Basic Usage
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module
import json


def main():
    """Basic test data generation example"""
    print("=== IT-02 Test Generator - Basic Example ===")
    
    # Initialize the test generator
    generator = Module()
    print("✓ Test Generator initialized")
    
    # Get available data types
    print("\n--- Available Data Types ---")
    result = generator.process({
        'operation': 'get_available_types',
        'params': {}
    })
    
    if result['status'] == 'success':
        types = result['result']
        print(f"Available types ({len(types)}):")
        for i, data_type in enumerate(types, 1):
            print(f"  {i}. {data_type}")
    
    # Generate sample data for each type
    print("\n--- Generating Sample Data ---")
    for data_type in types[:5]:  # Test first 5 types
        result = generator.process({
            'operation': 'generate_test_data',
            'params': {
                'data_type': data_type,
                'count': 2
            }
        })
        
        if result['status'] == 'success':
            print(f"✓ Generated {result['count']} {data_type} records")
            
            # Show sample record structure
            if result['result']:
                sample = result['result'][0]
                print(f"  Sample {data_type} record:")
                print(f"    ID: {sample['id']}")
                print(f"    Type: {sample['data_type']}")
                print(f"    Priority: {sample['priority']}")
                print(f"    Tags: {', '.join(sample['tags'])}")
        else:
            print(f"✗ Failed to generate {data_type}: {result.get('error', 'Unknown error')}")
    
    # Generate specific user data
    print("\n--- Generating User Data ---")
    result = generator.process({
        'operation': 'generate_test_data',
        'params': {
            'data_type': 'user_data',
            'count': 5
        }
    })
    
    if result['status'] == 'success':
        print(f"✓ Generated {result['count']} user records")
        
        # Show user data details
        for i, user in enumerate(result['result'], 1):
            content = user['content']
            print(f"  User {i}:")
            print(f"    Name: {content['name']}")
            print(f"    Email: {content['email']}")
            print(f"    Age: {content['age']}")
            print(f"    Occupation: {content['occupation']}")
            print(f"    Location: {content['location']}")
    
    # Generate memory items
    print("\n--- Generating Memory Items ---")
    result = generator.process({
        'operation': 'generate_test_data',
        'params': {
            'data_type': 'memory_items',
            'count': 3
        }
    })
    
    if result['status'] == 'success':
        print(f"✓ Generated {result['count']} memory items")
        
        # Show memory item details
        for i, memory in enumerate(result['result'], 1):
            content = memory['content']
            print(f"  Memory {i}:")
            print(f"    Type: {content['memory_type']}")
            print(f"    Topic: {content['topic']}")
            print(f"    Confidence: {content['confidence']:.2f}")
            print(f"    Access Count: {content['access_count']}")
    
    # Get generator statistics
    print("\n--- Generator Statistics ---")
    result = generator.process({
        'operation': 'get_generator_stats',
        'params': {}
    })
    
    if result['status'] == 'success':
        stats = result['result']
        print(f"  Available types: {stats['available_types']}")
        print(f"  Configuration: {len(stats['config'])} settings")
        print(f"  Seed: {stats['seed'] is not None}")
    
    # Health check
    print("\n--- Health Check ---")
    health = generator.health_check()
    print(f"  Status: {health['status']}")
    print(f"  Module: {health['module']}")
    print(f"  Version: {health['version']}")
    print(f"  Available types: {health['available_types']}")
    
    # Cleanup
    generator.close()
    print("\n✓ Test Generator closed")


if __name__ == '__main__':
    main()
