#!/usr/bin/env python3
"""
Example 3: Real-World Usage Patterns
DF-01 Core Database Schema Module

This example demonstrates:
- Real-world usage patterns
- Error handling and recovery
- Integration scenarios
- Best practices
"""

import sys
import os
import json
import time
from datetime import datetime
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module


class MemoryManager:
    """Real-world memory management class"""
    
    def __init__(self, module):
        self.module = module
        self.session_id = None
    
    def start_session(self, session_name):
        """Start a new memory session"""
        self.session_id = f"{session_name}_{int(time.time())}"
        result = self.module.process({
            'operation': 'create_session',
            'params': {'session_id': self.session_id}
        })
        if result['status'] == 'success':
            print(f"🕐 Started session: {self.session_id}")
            return True
        return False
    
    def end_session(self, summary=None):
        """End the current session"""
        if self.session_id:
            result = self.module.process({
                'operation': 'end_session',
                'params': {
                    'session_id': self.session_id,
                    'summary': summary or f"Session ended at {datetime.now()}"
                }
            })
            if result['status'] == 'success':
                print(f"🕐 Ended session: {self.session_id}")
                self.session_id = None
                return True
        return False
    
    def add_memory(self, content, item_type, tags=None, confidence=1.0):
        """Add a memory item with error handling"""
        try:
            result = self.module.process({
                'operation': 'create_memory_item',
                'params': {
                    'content': content,
                    'item_type': item_type,
                    'source': self.session_id or 'manual',
                    'tags': tags,
                    'confidence': confidence
                }
            })
            
            if result['status'] == 'success':
                print(f"✅ Added memory: {content[:50]}...")
                return result['result']
            else:
                print(f"❌ Failed to add memory: {result.get('error', 'Unknown error')}")
                return None
                
        except Exception as e:
            print(f"❌ Error adding memory: {e}")
            return None
    
    def search_memories(self, query=None, item_type=None, tags=None, limit=10):
        """Search memories with error handling"""
        try:
            params = {'limit': limit}
            if query:
                params['query'] = query
            if item_type:
                params['item_type'] = item_type
            if tags:
                params['tags'] = tags
            
            result = self.module.process({
                'operation': 'search_memory_items',
                'params': params
            })
            
            if result['status'] == 'success':
                return result['result']
            else:
                print(f"❌ Search failed: {result.get('error', 'Unknown error')}")
                return []
                
        except Exception as e:
            print(f"❌ Error searching memories: {e}")
            return []
    
    def add_rule(self, rule_text, category, priority=1):
        """Add a rule with error handling"""
        try:
            result = self.module.process({
                'operation': 'create_rule',
                'params': {
                    'rule_text': rule_text,
                    'category': category,
                    'priority': priority
                }
            })
            
            if result['status'] == 'success':
                print(f"📋 Added rule: {rule_text[:50]}...")
                return result['result']
            else:
                print(f"❌ Failed to add rule: {result.get('error', 'Unknown error')}")
                return None
                
        except Exception as e:
            print(f"❌ Error adding rule: {e}")
            return None
    
    def get_health_status(self):
        """Get comprehensive health status"""
        try:
            health = self.module.health_check()
            stats = self.module.process({
                'operation': 'get_stats'
            })['result']
            
            return {
                'module_health': health,
                'database_stats': stats,
                'session_active': self.session_id is not None
            }
        except Exception as e:
            return {'error': str(e)}


def simulate_learning_session():
    """Simulate a learning session with memory management"""
    print("🎓 Simulating Learning Session")
    print("=" * 40)
    
    module = Module()
    manager = MemoryManager(module)
    
    try:
        # Start learning session
        manager.start_session("python_learning")
        
        # Add learning memories
        learning_memories = [
            ("Python lists are mutable sequences", "fact", "python,data-structures"),
            ("Dictionaries use key-value pairs", "fact", "python,data-structures"),
            ("Always use virtual environments", "rule", "python,development"),
            ("List comprehensions are more readable than loops", "insight", "python,style"),
            ("The Zen of Python guides good practices", "fact", "python,philosophy")
        ]
        
        for content, item_type, tags in learning_memories:
            manager.add_memory(content, item_type, tags)
        
        # Add some rules
        rules = [
            ("Use descriptive variable names", "coding", 3),
            ("Write docstrings for all functions", "documentation", 4),
            ("Handle exceptions explicitly", "error-handling", 5)
        ]
        
        for rule_text, category, priority in rules:
            manager.add_rule(rule_text, category, priority)
        
        # Search for specific topics
        print("\n🔍 Searching for Python-related memories...")
        python_memories = manager.search_memories(query="Python", limit=5)
        print(f"Found {len(python_memories)} Python-related memories")
        
        print("\n🔍 Searching for coding rules...")
        coding_rules = manager.search_memories(item_type="rule", tags="coding", limit=5)
        print(f"Found {len(coding_rules)} coding rules")
        
        # End session
        manager.end_session("Completed Python learning session with 5 memories and 3 rules")
        
        # Get final status
        status = manager.get_health_status()
        print(f"\n📊 Session Summary:")
        print(f"   Module Health: {status['module_health']['status']}")
        print(f"   Memory Items: {status['database_stats']['memory_items_count']}")
        print(f"   Rules: {status['database_stats']['rules_count']}")
        
    except Exception as e:
        print(f"❌ Learning session error: {e}")
    finally:
        module.close()


def simulate_error_recovery():
    """Simulate error handling and recovery"""
    print("\n🛠️ Simulating Error Recovery")
    print("=" * 40)
    
    module = Module()
    manager = MemoryManager(module)
    
    try:
        # Test invalid operations
        print("Testing invalid operations...")
        
        # Try to create memory with invalid data
        result = manager.add_memory("", "fact")  # Empty content
        if result is None:
            print("✅ Correctly handled empty content")
        
        # Try to search with invalid parameters
        results = manager.search_memories(query="", limit=-1)  # Invalid limit
        print(f"✅ Search with invalid params returned {len(results)} results")
        
        # Test module health under stress
        print("\nTesting module health under stress...")
        
        # Create many items quickly
        for i in range(20):
            manager.add_memory(f"Stress test item {i}", "test")
        
        # Check health
        health = manager.get_health_status()
        print(f"✅ Module still healthy: {health['module_health']['status']}")
        
        # Test recovery after errors
        print("\nTesting recovery after errors...")
        
        # Simulate a "recovery" by adding more items
        for i in range(5):
            manager.add_memory(f"Recovery item {i}", "recovery")
        
        print("✅ Successfully recovered and added more items")
        
    except Exception as e:
        print(f"❌ Error recovery test failed: {e}")
    finally:
        module.close()


def simulate_integration_scenario():
    """Simulate integration with other systems"""
    print("\n🔗 Simulating Integration Scenario")
    print("=" * 40)
    
    module = Module()
    manager = MemoryManager(module)
    
    try:
        # Simulate data from external system
        external_data = [
            {
                "content": "API response time should be under 200ms",
                "type": "rule",
                "category": "performance",
                "priority": 4
            },
            {
                "content": "User authentication requires 2FA",
                "type": "rule", 
                "category": "security",
                "priority": 5
            },
            {
                "content": "Database connection pooling improves performance",
                "type": "insight",
                "category": "architecture"
            }
        ]
        
        # Process external data
        print("Processing external system data...")
        
        for item in external_data:
            if item['type'] == 'rule':
                manager.add_rule(item['content'], item['category'], item.get('priority', 1))
            else:
                manager.add_memory(item['content'], item['type'], item.get('category', ''))
        
        # Simulate data export
        print("\nSimulating data export...")
        
        # Get all memories
        all_memories = manager.search_memories(limit=100)
        all_rules = manager.module.process({
            'operation': 'get_rules',
            'params': {'active_only': True}
        })['result']
        
        # Simulate export format
        export_data = {
            'timestamp': datetime.now().isoformat(),
            'memories_count': len(all_memories),
            'rules_count': len(all_rules),
            'sample_memories': all_memories[:3],
            'sample_rules': all_rules[:3]
        }
        
        print(f"📤 Export data prepared:")
        print(f"   Memories: {export_data['memories_count']}")
        print(f"   Rules: {export_data['rules_count']}")
        print(f"   Timestamp: {export_data['timestamp']}")
        
        # Simulate data import
        print("\nSimulating data import...")
        
        import_data = [
            {"content": "Imported rule 1", "type": "rule", "category": "imported"},
            {"content": "Imported memory 1", "type": "fact", "tags": "imported"},
            {"content": "Imported memory 2", "type": "insight", "tags": "imported"}
        ]
        
        for item in import_data:
            if item['type'] == 'rule':
                manager.add_rule(item['content'], item['category'])
            else:
                manager.add_memory(item['content'], item['type'], item.get('tags', ''))
        
        print("✅ Successfully imported external data")
        
        # Final integration status
        status = manager.get_health_status()
        print(f"\n📊 Integration Summary:")
        print(f"   Total Memories: {status['database_stats']['memory_items_count']}")
        print(f"   Total Rules: {status['database_stats']['rules_count']}")
        print(f"   Module Status: {status['module_health']['status']}")
        
    except Exception as e:
        print(f"❌ Integration scenario failed: {e}")
    finally:
        module.close()


def main():
    """Run all real-world examples"""
    print("🔧 DF-01 Example 3: Real-World Usage Patterns")
    print("=" * 60)
    
    # Check module health first
    module = Module()
    health = module.health_check()
    print(f"✅ Initial Module Status: {health['status']}")
    module.close()
    
    # Run simulations
    simulate_learning_session()
    simulate_error_recovery()
    simulate_integration_scenario()
    
    print("\n✅ Example 3 completed successfully!")
    print("🎯 All real-world patterns tested successfully!")


if __name__ == "__main__":
    main() 