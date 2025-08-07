#!/usr/bin/env python3
"""
IT-01 Example 1: Basic Module Registration and Messaging
Phoenix Memory System - Integration Hub Basic Usage
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module
import time


def main():
    """Basic integration hub usage example"""
    print("=== IT-01 Integration Hub - Basic Example ===")
    
    # Initialize the integration hub
    hub = Module()
    print("✓ Integration Hub initialized")
    
    # Register some modules
    modules_to_register = [
        {
            'module_id': 'DF-01',
            'module_info': {
                'name': 'Database Foundation',
                'type': 'data',
                'version': '1.0.0'
            }
        },
        {
            'module_id': 'AI-01',
            'module_info': {
                'name': 'AI Processor',
                'type': 'ai',
                'version': '1.0.0'
            }
        },
        {
            'module_id': 'UI-01',
            'module_info': {
                'name': 'User Interface',
                'type': 'ui',
                'version': '1.0.0'
            }
        }
    ]
    
    print("\n--- Registering Modules ---")
    for module in modules_to_register:
        result = hub.process({
            'operation': 'register_module',
            'params': module
        })
        if result['status'] == 'success':
            print(f"✓ Registered {module['module_id']}: {module['module_info']['name']}")
        else:
            print(f"✗ Failed to register {module['module_id']}: {result.get('error', 'Unknown error')}")
    
    # Get all registered modules
    print("\n--- Registered Modules ---")
    result = hub.process({
        'operation': 'get_all_modules',
        'params': {}
    })
    
    if result['status'] == 'success':
        modules = result['result']
        for module_id, module_data in modules.items():
            info = module_data['info']
            print(f"  {module_id}: {info['name']} ({info['type']}) v{info['version']}")
    
    # Send some test messages
    print("\n--- Sending Messages ---")
    
    # Database sends data to AI
    result = hub.process({
        'operation': 'send_message',
        'params': {
            'source': 'DF-01',
            'destination': 'AI-01',
            'message_type': 'data_ready',
            'payload': {
                'data_id': 'example_123',
                'size': 2048,
                'format': 'json'
            }
        }
    })
    
    if result['status'] == 'success':
        print(f"✓ Sent data_ready message: {result['result']}")
    
    # AI sends result to UI
    result = hub.process({
        'operation': 'send_message',
        'params': {
            'source': 'AI-01',
            'destination': 'UI-01',
            'message_type': 'analysis_complete',
            'payload': {
                'result': 'success',
                'confidence': 0.95,
                'processing_time': 1.2
            }
        }
    })
    
    if result['status'] == 'success':
        print(f"✓ Sent analysis_complete message: {result['result']}")
    
    # Broadcast system message
    result = hub.process({
        'operation': 'broadcast_message',
        'params': {
            'source': 'SYSTEM',
            'message_type': 'system_notification',
            'payload': {
                'message': 'Example workflow completed successfully',
                'timestamp': time.time()
            }
        }
    })
    
    if result['status'] == 'success':
        print(f"✓ Sent broadcast message: {result['result']}")
    
    # Get hub statistics
    print("\n--- Hub Statistics ---")
    result = hub.process({
        'operation': 'get_hub_stats',
        'params': {}
    })
    
    if result['status'] == 'success':
        stats = result['result']
        print(f"  Registered modules: {stats['registered_modules']}")
        print(f"  Messages sent: {stats['message_bus_stats']['stats']['messages_sent']}")
        print(f"  Messages received: {stats['message_bus_stats']['stats']['messages_received']}")
        print(f"  Messages delivered: {stats['message_bus_stats']['stats']['messages_delivered']}")
        print(f"  Routing rules: {stats['routing_rules']}")
    
    # Health check
    print("\n--- Health Check ---")
    health = hub.health_check()
    print(f"  Status: {health['status']}")
    print(f"  Module: {health['module']}")
    print(f"  Version: {health['version']}")
    
    # Cleanup
    hub.close()
    print("\n✓ Integration Hub closed")


if __name__ == '__main__':
    main()
