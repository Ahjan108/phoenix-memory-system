#!/usr/bin/env python3
"""
IT-01 Example 2: Advanced Routing and Subscription Patterns
Phoenix Memory System - Integration Hub Advanced Usage
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module
import time
import threading


def message_handler(message):
    """Example message handler function"""
    print(f"  📨 Received: {message.message_type} from {message.source} to {message.destination}")
    print(f"     Payload: {message.payload}")


def main():
    """Advanced integration hub usage example"""
    print("=== IT-01 Integration Hub - Advanced Example ===")
    
    # Initialize the integration hub
    hub = Module()
    print("✓ Integration Hub initialized")
    
    # Register modules with different types
    modules = [
        {'id': 'DF-01', 'name': 'Database', 'type': 'data'},
        {'id': 'AI-01', 'name': 'AI Processor', 'type': 'ai'},
        {'id': 'AI-02', 'name': 'Pattern Detector', 'type': 'ai'},
        {'id': 'UI-01', 'name': 'Web Dashboard', 'type': 'ui'},
        {'id': 'UI-02', 'name': 'Mobile App', 'type': 'ui'},
        {'id': 'EN-01', 'name': 'Engine', 'type': 'engine'}
    ]
    
    print("\n--- Registering Modules ---")
    for module in modules:
        result = hub.process({
            'operation': 'register_module',
            'params': {
                'module_id': module['id'],
                'module_info': {
                    'name': module['name'],
                    'type': module['type'],
                    'version': '1.0.0'
                }
            }
        })
        if result['status'] == 'success':
            print(f"✓ Registered {module['id']}: {module['name']}")
    
    # Add routing rules
    print("\n--- Adding Routing Rules ---")
    routing_rules = [
        {
            'name': 'ai_data_rule',
            'condition': 'message_type == "data_ready" and destination.startswith("AI-")',
            'action': 'forward_to_ai_processors'
        },
        {
            'name': 'ui_notification_rule',
            'condition': 'message_type == "analysis_complete"',
            'action': 'broadcast_to_ui_modules'
        },
        {
            'name': 'error_handling_rule',
            'condition': 'message_type == "error"',
            'action': 'log_and_notify_admin'
        }
    ]
    
    for rule in routing_rules:
        result = hub.process({
            'operation': 'add_routing_rule',
            'params': {'rule': rule}
        })
        if result['status'] == 'success':
            print(f"✓ Added routing rule: {rule['name']}")
    
    # Subscribe to different message patterns
    print("\n--- Setting Up Subscriptions ---")
    
    # Subscribe to all AI messages
    result = hub.process({
        'operation': 'subscribe_to_module',
        'params': {
            'subscriber_id': 'AI-MONITOR',
            'target_module': 'AI-01'
        }
    })
    print("✓ Subscribed to AI-01 messages")
    
    # Subscribe to all UI messages
    result = hub.process({
        'operation': 'subscribe_to_module',
        'params': {
            'subscriber_id': 'UI-MONITOR',
            'target_module': 'UI-01'
        }
    })
    print("✓ Subscribed to UI-01 messages")
    
    # Subscribe to wildcard (all messages)
    result = hub.process({
        'operation': 'subscribe_to_module',
        'params': {
            'subscriber_id': 'SYSTEM-MONITOR',
            'target_module': '*'
        }
    })
    print("✓ Subscribed to all messages (wildcard)")
    
    # Simulate complex workflow
    print("\n--- Simulating Complex Workflow ---")
    
    # Phase 1: Data preparation
    print("  Phase 1: Data preparation")
    hub.process({
        'operation': 'send_message',
        'params': {
            'source': 'DF-01',
            'destination': 'AI-01',
            'message_type': 'data_ready',
            'payload': {
                'data_id': 'workflow_456',
                'size': 4096,
                'format': 'json',
                'priority': 'high'
            }
        }
    })
    
    # Phase 2: AI processing
    print("  Phase 2: AI processing")
    hub.process({
        'operation': 'send_message',
        'params': {
            'source': 'AI-01',
            'destination': 'AI-02',
            'message_type': 'pattern_analysis',
            'payload': {
                'data_id': 'workflow_456',
                'patterns_found': 3,
                'confidence': 0.87
            }
        }
    })
    
    # Phase 3: Pattern detection
    print("  Phase 3: Pattern detection")
    hub.process({
        'operation': 'send_message',
        'params': {
            'source': 'AI-02',
            'destination': 'UI-01',
            'message_type': 'analysis_complete',
            'payload': {
                'data_id': 'workflow_456',
                'result': 'patterns_detected',
                'patterns': ['pattern_a', 'pattern_b', 'pattern_c'],
                'confidence': 0.87,
                'processing_time': 2.3
            }
        }
    })
    
    # Phase 4: UI notification
    print("  Phase 4: UI notification")
    hub.process({
        'operation': 'send_message',
        'params': {
            'source': 'UI-01',
            'destination': 'UI-02',
            'message_type': 'notification',
            'payload': {
                'type': 'analysis_complete',
                'message': 'Pattern analysis completed',
                'timestamp': time.time()
            }
        }
    })
    
    # Phase 5: Engine processing
    print("  Phase 5: Engine processing")
    hub.process({
        'operation': 'send_message',
        'params': {
            'source': 'EN-01',
            'destination': 'DF-01',
            'message_type': 'save_request',
            'payload': {
                'action': 'save_results',
                'data': {
                    'workflow_id': 'workflow_456',
                    'results': 'analysis_results',
                    'timestamp': time.time()
                }
            }
        }
    })
    
    # Broadcast completion
    print("  Phase 6: Broadcast completion")
    hub.process({
        'operation': 'broadcast_message',
        'params': {
            'source': 'SYSTEM',
            'message_type': 'workflow_complete',
            'payload': {
                'workflow_id': 'workflow_456',
                'status': 'success',
                'modules_involved': ['DF-01', 'AI-01', 'AI-02', 'UI-01', 'UI-02', 'EN-01'],
                'total_time': 3.5
            }
        }
    })
    
    # Wait for message processing
    time.sleep(0.5)
    
    # Get detailed statistics
    print("\n--- Detailed Statistics ---")
    result = hub.process({
        'operation': 'get_hub_stats',
        'params': {}
    })
    
    if result['status'] == 'success':
        stats = result['result']
        print(f"  Registered modules: {stats['registered_modules']}")
        print(f"  Routing rules: {stats['routing_rules']}")
        
        bus_stats = stats['message_bus_stats']
        print(f"  Messages sent: {bus_stats['stats']['messages_sent']}")
        print(f"  Messages received: {bus_stats['stats']['messages_received']}")
        print(f"  Messages delivered: {bus_stats['stats']['messages_delivered']}")
        print(f"  Messages failed: {bus_stats['stats']['messages_failed']}")
        print(f"  Active subscribers: {bus_stats['stats']['active_subscribers']}")
        print(f"  Queue size: {bus_stats['queue_size']}")
        print(f"  History size: {bus_stats['history_size']}")
    
    # Get module status for each module
    print("\n--- Module Status ---")
    for module in modules:
        result = hub.process({
            'operation': 'get_module_status',
            'params': {'module_id': module['id']}
        })
        
        if result['status'] == 'success' and result['result']:
            status = result['result']
            print(f"  {module['id']}: {status['info']['name']} - {status['status']}")
        else:
            print(f"  {module['id']}: Status unavailable")
    
    # Test error handling
    print("\n--- Error Handling Test ---")
    result = hub.process({
        'operation': 'send_message',
        'params': {
            'source': 'TEST',
            'destination': 'NONEXISTENT',
            'message_type': 'error_test',
            'payload': {'error': 'test_error'}
        }
    })
    
    if result['status'] == 'success':
        print("✓ Error handling test completed")
    
    # Cleanup
    hub.close()
    print("\n✓ Integration Hub closed")


if __name__ == '__main__':
    main()
