#!/usr/bin/env python3
"""
UI-01 Example 1: Basic Dashboard Usage
Phoenix Memory System - Web Dashboard

This example demonstrates basic dashboard setup and usage.
"""

import sys
import os
import time

# Add the module directory to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module


def main():
    """Basic dashboard usage example"""
    print("🚀 UI-01 Example 1: Basic Dashboard Usage")
    print("=" * 50)
    
    # Initialize the module
    print("1. Initializing UI-01 module...")
    module = Module()
    
    # Check module health
    print("2. Checking module health...")
    health = module.health_check()
    print(f"   Health status: {health['status']}")
    print(f"   Module: {health['module']}")
    print(f"   Version: {health['version']}")
    
    # Start the dashboard
    print("3. Starting dashboard...")
    result = module.process({'operation': 'start_dashboard'})
    print(f"   Dashboard status: {result['status']}")
    if 'url' in result:
        print(f"   Dashboard URL: {result['url']}")
    
    # Wait a moment for server to start
    time.sleep(3)
    
    # Get dashboard status
    print("4. Getting dashboard status...")
    status = module.process({'operation': 'get_dashboard_status'})
    print(f"   Running: {status['result']['running']}")
    print(f"   URL: {status['result']['url']}")
    
    # Get analytics
    print("5. Getting analytics...")
    analytics = module.process({'operation': 'get_analytics'})
    print(f"   Total memories: {analytics['result']['total_memories']}")
    print(f"   Active rules: {analytics['result']['active_rules']}")
    print(f"   Conflicts: {analytics['result']['conflicts']}")
    print(f"   Patterns: {analytics['result']['patterns']}")
    
    # Search memories
    print("6. Searching memories...")
    search_result = module.process({
        'operation': 'search_memories',
        'params': {'query': 'Phoenix', 'limit': 5}
    })
    print(f"   Found {len(search_result['result']['memories'])} memories")
    for memory in search_result['result']['memories']:
        print(f"   - {memory['title']}")
    
    # Get alerts
    print("7. Getting alerts...")
    alerts = module.process({'operation': 'get_alerts'})
    print(f"   Total alerts: {alerts['result']['total']}")
    print(f"   Unread alerts: {alerts['result']['unread']}")
    
    # Update dashboard data
    print("8. Updating dashboard data...")
    update_result = module.process({
        'operation': 'update_dashboard_data',
        'params': {
            'data': {
                'memories': [
                    {
                        'id': 999,
                        'title': 'Example Memory',
                        'content': 'This is an example memory created by the demo',
                        'created_at': '2024-01-20T15:30:00Z',
                        'tags': ['example', 'demo']
                    }
                ],
                'alerts': [
                    {
                        'id': 999,
                        'type': 'success',
                        'message': 'Example memory added successfully'
                    }
                ]
            }
        }
    })
    print(f"   Update status: {update_result['status']}")
    
    # Get updated analytics
    print("9. Getting updated analytics...")
    updated_analytics = module.process({'operation': 'get_analytics'})
    print(f"   Updated total memories: {updated_analytics['result']['total_memories']}")
    
    # Test schema
    print("10. Getting module schema...")
    schema = module.get_schema()
    print(f"   Input properties: {len(schema['input']['properties'])}")
    print(f"   Output properties: {len(schema['output']['properties'])}")
    
    # Run tests
    print("11. Running module tests...")
    test_results = module.test()
    print(f"   Tests passed: {test_results['passed']}")
    print(f"   Tests failed: {test_results['failed']}")
    
    # Stop dashboard
    print("12. Stopping dashboard...")
    stop_result = module.process({'operation': 'stop_dashboard'})
    print(f"   Stop status: {stop_result['status']}")
    
    # Close module
    print("13. Closing module...")
    module.close()
    
    print("\n✅ Basic dashboard usage completed successfully!")
    print("\nKey Features Demonstrated:")
    print("- Module initialization and health checks")
    print("- Dashboard start/stop functionality")
    print("- Analytics and metrics retrieval")
    print("- Memory search capabilities")
    print("- Alert system integration")
    print("- Data update operations")
    print("- Schema validation")
    print("- Comprehensive testing")


if __name__ == "__main__":
    main() 