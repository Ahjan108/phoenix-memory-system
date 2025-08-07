#!/usr/bin/env python3
"""AI-02 Example 3: Behavioral Pattern Analysis"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module

def main():
    print("🚀 AI-02 Pattern Recognizer - Example 3: Behavioral Analysis")
    
    module = Module()
    
    # Complex event sequence
    events = [
        {'type': 'login', 'user': 'alice', 'timestamp': '2024-01-20T09:00:00Z'},
        {'type': 'page_view', 'user': 'alice', 'timestamp': '2024-01-20T09:01:00Z'},
        {'type': 'click', 'user': 'alice', 'timestamp': '2024-01-20T09:02:00Z'},
        {'type': 'login', 'user': 'bob', 'timestamp': '2024-01-20T09:15:00Z'},
        {'type': 'page_view', 'user': 'bob', 'timestamp': '2024-01-20T09:16:00Z'},
        {'type': 'error', 'user': 'bob', 'timestamp': '2024-01-20T09:17:00Z'},
        {'type': 'logout', 'user': 'alice', 'timestamp': '2024-01-20T09:30:00Z'},
    ]
    
    result = module.process({
        "operation": "analyze_behavior_patterns",
        "params": {"events": events}
    })
    
    print("📊 Behavioral Analysis Results:")
    analysis = result['result']
    print(f"  Total events: {analysis['total_events']}")
    print(f"  User activity: {analysis['user_activity']}")
    print(f"  Event types: {analysis['event_types']}")
    print(f"  Hour patterns: {analysis['hour_patterns']}")
    
    module.close()
    print("✅ Behavioral analysis completed!")

if __name__ == "__main__":
    main()