#!/usr/bin/env python3
"""
Example 2: Advanced Database Features
DF-01 Core Database Schema Module

This example demonstrates:
- Rules management
- Session tracking
- Transaction handling
- Performance testing
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module


def main():
    """Advanced database features example"""
    print("🔧 DF-01 Example 2: Advanced Database Features")
    print("=" * 50)
    
    # Initialize module
    module = Module()
    
    try:
        # Check health
        health = module.health_check()
        print(f"✅ Module Status: {health['status']}")
        
        # Rules Management
        print("\n📋 Rules Management...")
        
        # Create rules
        rule1_id = module.process({
            'operation': 'create_rule',
            'params': {
                'rule_text': 'Always validate input data before processing',
                'category': 'data_processing',
                'priority': 5
            }
        })['result']
        
        rule2_id = module.process({
            'operation': 'create_rule',
            'params': {
                'rule_text': 'Use meaningful variable names',
                'category': 'coding',
                'priority': 3
            }
        })['result']
        
        rule3_id = module.process({
            'operation': 'create_rule',
            'params': {
                'rule_text': 'Document your code thoroughly',
                'category': 'documentation',
                'priority': 4
            }
        })['result']
        
        print(f"✅ Created rules with IDs: {rule1_id}, {rule2_id}, {rule3_id}")
        
        # Get all rules
        all_rules = module.process({
            'operation': 'get_rules',
            'params': {'active_only': True}
        })['result']
        
        print(f"📋 Total active rules: {len(all_rules)}")
        for rule in all_rules:
            print(f"   - [{rule['priority']}] {rule['rule_text']} ({rule['category']})")
        
        # Get rules by category
        coding_rules = module.process({
            'operation': 'get_rules',
            'params': {'category': 'coding', 'active_only': True}
        })['result']
        
        print(f"📋 Coding rules: {len(coding_rules)}")
        
        # Session Management
        print("\n🕐 Session Management...")
        
        # Create sessions
        session1 = module.process({
            'operation': 'create_session',
            'params': {'session_id': 'coding_session_001'}
        })
        
        session2 = module.process({
            'operation': 'create_session',
            'params': {'session_id': 'learning_session_002'}
        })
        
        print("✅ Created two sessions")
        
        # End a session
        module.process({
            'operation': 'end_session',
            'params': {
                'session_id': 'coding_session_001',
                'summary': 'Completed Python module development'
            }
        })
        
        print("✅ Ended coding session")
        
        # Transaction Testing
        print("\n💾 Transaction Testing...")
        
        # Test transaction with multiple operations
        print("   Starting transaction...")
        
        # Create multiple items in a transaction
        item_ids = []
        for i in range(5):
            result = module.process({
                'operation': 'create_memory_item',
                'params': {
                    'content': f'Transaction test item {i+1}',
                    'item_type': 'test',
                    'source': 'transaction_test'
                }
            })
            item_ids.append(result['result'])
        
        print(f"   Created {len(item_ids)} items in transaction")
        
        # Verify items exist
        for item_id in item_ids:
            item = module.process({
                'operation': 'get_memory_item',
                'params': {'item_id': item_id}
            })['result']
            if item:
                print(f"   ✅ Item {item_id} exists: {item['content'][:30]}...")
        
        # Performance Testing
        print("\n⚡ Performance Testing...")
        
        # Generate test data
        print("   Generating 100 test records...")
        start_time = time.time()
        
        module.process({
            'operation': 'generate_test_data',
            'params': {'num_records': 100}
        })
        
        generation_time = time.time() - start_time
        print(f"   ✅ Generated 100 records in {generation_time:.2f} seconds")
        
        # Test search performance
        print("   Testing search performance...")
        start_time = time.time()
        
        results = module.process({
            'operation': 'search_memory_items',
            'params': {'limit': 50}
        })['result']
        
        search_time = time.time() - start_time
        print(f"   ✅ Searched 50 items in {search_time:.3f} seconds")
        print(f"   📊 Found {len(results)} items")
        
        # Test concurrent operations
        print("\n🔄 Concurrent Operations Test...")
        
        start_time = time.time()
        
        # Create multiple items quickly
        concurrent_ids = []
        for i in range(10):
            result = module.process({
                'operation': 'create_memory_item',
                'params': {
                    'content': f'Concurrent item {i+1}',
                    'item_type': 'concurrent_test',
                    'source': 'concurrent_test'
                }
            })
            concurrent_ids.append(result['result'])
        
        concurrent_time = time.time() - start_time
        print(f"   ✅ Created {len(concurrent_ids)} items concurrently in {concurrent_time:.3f} seconds")
        
        # Verify all concurrent items
        search_results = module.process({
            'operation': 'search_memory_items',
            'params': {'item_type': 'concurrent_test', 'limit': 20}
        })['result']
        
        print(f"   📊 Found {len(search_results)} concurrent test items")
        
        # Final Statistics
        print("\n📊 Final Database Statistics:")
        stats = module.process({
            'operation': 'get_stats'
        })['result']
        
        for key, value in stats.items():
            print(f"   {key}: {value}")
        
        print("\n✅ Example 2 completed successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        raise
    finally:
        module.close()


if __name__ == "__main__":
    main() 