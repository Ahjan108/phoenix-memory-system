#!/usr/bin/env python3
"""
Example 1: Basic Database Operations
DF-01 Core Database Schema Module

This example demonstrates:
- Database initialization
- Creating memory items
- Retrieving and updating items
- Basic search functionality
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module


def main():
    """Basic database operations example"""
    print("🔧 DF-01 Example 1: Basic Database Operations")
    print("=" * 50)
    
    # Initialize module
    module = Module()
    
    try:
        # Check health
        health = module.health_check()
        print(f"✅ Module Status: {health['status']}")
        print(f"📊 Database Stats: {health['database_stats']}")
        
        # Create memory items
        print("\n📝 Creating memory items...")
        
        item1_id = module.process({
            'operation': 'create_memory_item',
            'params': {
                'content': 'Python is a high-level programming language',
                'item_type': 'fact',
                'source': 'programming_knowledge',
                'tags': 'python,programming,language',
                'confidence': 0.95
            }
        })['result']
        
        item2_id = module.process({
            'operation': 'create_memory_item',
            'params': {
                'content': 'Always write tests for your code',
                'item_type': 'rule',
                'source': 'best_practices',
                'tags': 'testing,quality,development',
                'confidence': 0.9
            }
        })['result']
        
        item3_id = module.process({
            'operation': 'create_memory_item',
            'params': {
                'content': 'Machine learning requires good data preprocessing',
                'item_type': 'insight',
                'source': 'ml_experience',
                'tags': 'machine-learning,data,preprocessing',
                'confidence': 0.85
            }
        })['result']
        
        print(f"✅ Created items with IDs: {item1_id}, {item2_id}, {item3_id}")
        
        # Retrieve items
        print("\n🔍 Retrieving memory items...")
        
        item1 = module.process({
            'operation': 'get_memory_item',
            'params': {'item_id': item1_id}
        })['result']
        
        print(f"📄 Item 1: {item1['content']}")
        print(f"   Type: {item1['type']}, Tags: {item1['tags']}")
        
        # Update an item
        print("\n✏️ Updating memory item...")
        
        success = module.process({
            'operation': 'update_memory_item',
            'params': {
                'item_id': item2_id,
                'content': 'Always write comprehensive tests for your code',
                'tags': 'testing,quality,development,best-practice'
            }
        })['status']
        
        print(f"✅ Update successful: {success == 'success'}")
        
        # Search items
        print("\n🔍 Searching memory items...")
        
        # Search by content
        python_items = module.process({
            'operation': 'search_memory_items',
            'params': {'query': 'Python', 'limit': 5}
        })['result']
        
        print(f"📋 Found {len(python_items)} items containing 'Python'")
        for item in python_items:
            print(f"   - {item['content'][:50]}...")
        
        # Search by type
        facts = module.process({
            'operation': 'search_memory_items',
            'params': {'item_type': 'fact', 'limit': 10}
        })['result']
        
        print(f"📋 Found {len(facts)} fact items")
        
        # Search by tags
        testing_items = module.process({
            'operation': 'search_memory_items',
            'params': {'tags': 'testing', 'limit': 10}
        })['result']
        
        print(f"📋 Found {len(testing_items)} items tagged with 'testing'")
        
        # Get final stats
        print("\n📊 Final Database Statistics:")
        stats = module.process({
            'operation': 'get_stats'
        })['result']
        
        for key, value in stats.items():
            print(f"   {key}: {value}")
        
        print("\n✅ Example 1 completed successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        raise
    finally:
        module.close()


if __name__ == "__main__":
    main() 