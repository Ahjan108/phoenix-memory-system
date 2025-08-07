#!/usr/bin/env python3
"""
UI-01 Example 2: Advanced Dashboard Features
Phoenix Memory System - Web Dashboard

This example demonstrates advanced dashboard features including:
- Custom analytics with filters
- Advanced search capabilities
- Alert management
- Performance monitoring
- Real-time data updates
"""

import sys
import os
import time
import json
import threading

# Add the module directory to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module


def simulate_memory_activity(module):
    """Simulate memory system activity"""
    print("   📊 Simulating memory activity...")
    
    # Add various types of memories
    memories = [
        {
            'id': 1001,
            'title': 'Machine Learning Pattern',
            'content': 'Detected new learning pattern in user behavior',
            'created_at': '2024-01-20T16:00:00Z',
            'tags': ['ai', 'pattern', 'learning']
        },
        {
            'id': 1002,
            'title': 'System Performance Alert',
            'content': 'Memory usage approaching 90% capacity',
            'created_at': '2024-01-20T16:05:00Z',
            'tags': ['system', 'performance', 'alert']
        },
        {
            'id': 1003,
            'title': 'Conflict Resolution',
            'content': 'Automatically resolved duplicate memory conflict',
            'created_at': '2024-01-20T16:10:00Z',
            'tags': ['conflict', 'resolution', 'auto']
        }
    ]
    
    alerts = [
        {
            'id': 1001,
            'type': 'warning',
            'message': 'Memory storage at 85% capacity'
        },
        {
            'id': 1002,
            'type': 'success',
            'message': 'New pattern detected with 92% confidence'
        },
        {
            'id': 1003,
            'type': 'info',
            'message': 'System backup completed successfully'
        }
    ]
    
    # Update dashboard with new data
    module.process({
        'operation': 'update_dashboard_data',
        'params': {
            'data': {
                'memories': memories,
                'alerts': alerts
            }
        }
    })
    
    print("   ✅ Memory activity simulation completed")


def advanced_search_demo(module):
    """Demonstrate advanced search capabilities"""
    print("\n🔍 Advanced Search Demo")
    print("-" * 30)
    
    # Search by different criteria
    search_queries = [
        {'query': 'pattern', 'description': 'Searching for pattern-related memories'},
        {'query': 'system', 'description': 'Searching for system-related memories'},
        {'query': 'ai', 'description': 'Searching for AI-related memories'},
        {'query': '', 'description': 'Getting all memories (empty query)'}
    ]
    
    for search in search_queries:
        print(f"\n   {search['description']}...")
        result = module.process({
            'operation': 'search_memories',
            'params': {
                'query': search['query'],
                'limit': 10,
                'offset': 0
            }
        })
        
        print(f"   Found {len(result['memories'])} memories")
        for memory in result['memories'][:3]:  # Show first 3
            print(f"   - {memory['title']} ({', '.join(memory.get('tags', []))})")
    
    # Test pagination
    print("\n   Testing pagination...")
    result = module.process({
        'operation': 'search_memories',
        'params': {
            'query': '',
            'limit': 2,
            'offset': 0
        }
    })
    print(f"   Page 1: {len(result['memories'])} memories")
    
    result = module.process({
        'operation': 'search_memories',
        'params': {
            'query': '',
            'limit': 2,
            'offset': 2
        }
    })
    print(f"   Page 2: {len(result['memories'])} memories")


def analytics_demo(module):
    """Demonstrate advanced analytics features"""
    print("\n📊 Advanced Analytics Demo")
    print("-" * 30)
    
    # Get basic analytics
    print("   Getting basic analytics...")
    analytics = module.process({'operation': 'get_analytics'})
    
    print(f"   📈 Memory Growth: {analytics.get('memory_growth', 0)}%")
    print(f"   🔄 Conflict Resolution Rate: {analytics.get('conflict_resolution_rate', 0)}%")
    print(f"   🎯 Pattern Confidence Average: {analytics.get('pattern_confidence_avg', 0)}%")
    
    # Get analytics with recent activity filter
    print("\n   Getting recent activity...")
    recent_analytics = module.process({
        'operation': 'get_analytics',
        'params': {'filters': {'recent': True}}
    })
    
    if 'recent_activity' in recent_analytics:
        print(f"   Recent activities: {len(recent_analytics['recent_activity'])}")
        for activity in recent_analytics['recent_activity'][:3]:
            print(f"   - {activity['action']}: {activity['description']}")


def alert_management_demo(module):
    """Demonstrate alert management features"""
    print("\n⚠️ Alert Management Demo")
    print("-" * 30)
    
    # Get all alerts
    print("   Getting all alerts...")
    all_alerts = module.process({'operation': 'get_alerts'})
    print(f"   Total alerts: {all_alerts['total']}")
    print(f"   Unread alerts: {all_alerts['unread']}")
    
    # Get alerts by type
    alert_types = ['warning', 'success', 'info']
    for alert_type in alert_types:
        print(f"\n   Getting {alert_type} alerts...")
        alerts = module.process({
            'operation': 'get_alerts',
            'params': {'types': [alert_type]}
        })
        print(f"   {alert_type.capitalize()} alerts: {len(alerts['alerts'])}")
        for alert in alerts['alerts'][:2]:  # Show first 2
            print(f"   - {alert['message']}")


def performance_monitoring_demo(module):
    """Demonstrate performance monitoring"""
    print("\n⚡ Performance Monitoring Demo")
    print("-" * 30)
    
    # Test response times for different operations
    operations = [
        'get_dashboard_status',
        'get_analytics',
        'search_memories',
        'get_alerts'
    ]
    
    for operation in operations:
        start_time = time.time()
        result = module.process({'operation': operation})
        end_time = time.time()
        
        response_time = (end_time - start_time) * 1000  # Convert to milliseconds
        print(f"   {operation}: {response_time:.2f}ms")
    
    # Test concurrent access
    print("\n   Testing concurrent access...")
    
    def concurrent_worker(worker_id):
        for i in range(5):
            result = module.process({'operation': 'get_dashboard_status'})
            time.sleep(0.1)
    
    threads = []
    for i in range(3):
        thread = threading.Thread(target=concurrent_worker, args=(i,))
        threads.append(thread)
        thread.start()
    
    for thread in threads:
        thread.join()
    
    print("   ✅ Concurrent access test completed")


def real_time_updates_demo(module):
    """Demonstrate real-time updates"""
    print("\n🔄 Real-time Updates Demo")
    print("-" * 30)
    
    # Start dashboard if not running
    status = module.process({'operation': 'get_dashboard_status'})
    if not status['running']:
        print("   Starting dashboard for real-time demo...")
        module.process({'operation': 'start_dashboard'})
        time.sleep(2)
    
    # Simulate real-time data updates
    for i in range(3):
        print(f"   Update {i+1}/3: Adding new memory...")
        
        new_memory = {
            'id': 2000 + i,
            'title': f'Real-time Memory {i+1}',
            'content': f'This is real-time memory update {i+1}',
            'created_at': time.strftime('%Y-%m-%dT%H:%M:%SZ'),
            'tags': ['realtime', f'update{i+1}']
        }
        
        new_alert = {
            'id': 2000 + i,
            'type': 'success',
            'message': f'Real-time update {i+1} completed'
        }
        
        module.process({
            'operation': 'update_dashboard_data',
            'params': {
                'data': {
                    'memories': [new_memory],
                    'alerts': [new_alert]
                }
            }
        })
        
        time.sleep(1)
    
    print("   ✅ Real-time updates completed")


def main():
    """Advanced dashboard features demo"""
    print("🚀 UI-01 Example 2: Advanced Dashboard Features")
    print("=" * 60)
    
    # Initialize the module
    print("1. Initializing UI-01 module...")
    module = Module()
    
    # Check health
    health = module.health_check()
    print(f"   Health: {health['status']}")
    
    # Start dashboard
    print("2. Starting dashboard...")
    module.process({'operation': 'start_dashboard'})
    time.sleep(2)
    
    # Run advanced demos
    try:
        # Simulate memory activity
        simulate_memory_activity(module)
        
        # Advanced search demo
        advanced_search_demo(module)
        
        # Analytics demo
        analytics_demo(module)
        
        # Alert management demo
        alert_management_demo(module)
        
        # Performance monitoring demo
        performance_monitoring_demo(module)
        
        # Real-time updates demo
        real_time_updates_demo(module)
        
        # Final analytics check
        print("\n📊 Final Analytics Check")
        print("-" * 30)
        final_analytics = module.process({'operation': 'get_analytics'})
        print(f"   Final memory count: {final_analytics['total_memories']}")
        print(f"   Final pattern count: {final_analytics['patterns']}")
        
    except Exception as e:
        print(f"   ❌ Error during demo: {e}")
    
    finally:
        # Cleanup
        print("\n3. Cleaning up...")
        module.process({'operation': 'stop_dashboard'})
        module.close()
    
    print("\n✅ Advanced dashboard features demo completed!")
    print("\nAdvanced Features Demonstrated:")
    print("- Advanced search with pagination")
    print("- Custom analytics with filters")
    print("- Alert type filtering")
    print("- Performance monitoring")
    print("- Real-time data updates")
    print("- Concurrent access handling")
    print("- Memory activity simulation")


if __name__ == "__main__":
    main() 