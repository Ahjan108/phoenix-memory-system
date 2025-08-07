#!/usr/bin/env python3
"""
Example 1: Basic Conflict Detection
AI-01 Conflict Detector Module
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module
from ai_01 import generate_test_rules


def main():
    """Demonstrate basic conflict detection"""
    print("🚀 AI-01 Conflict Detector - Example 1: Basic Detection")
    print("=" * 60)
    
    # Initialize module
    module = Module()
    print(f"✅ Module initialized: {module.name} v{module.version}")
    
    # Health check
    health = module.health_check()
    print(f"✅ Health status: {health['status']}")
    
    # Generate test rules with known conflicts
    print("\n📋 Generating test rules with conflicts...")
    rules = [
        {'id': '1', 'text': 'Users must always enable notifications', 'category': 'security'},
        {'id': '2', 'text': 'Users should never enable notifications', 'category': 'privacy'},
        {'id': '3', 'text': 'System must increase memory usage', 'category': 'performance'},
        {'id': '4', 'text': 'System should decrease memory usage', 'category': 'efficiency'},
        {'id': '5', 'text': 'Files must be saved automatically', 'category': 'convenience'},
        {'id': '6', 'text': 'Files should not be saved automatically', 'category': 'control'},
        {'id': '7', 'text': 'Security must be enabled by default', 'category': 'security'},
        {'id': '8', 'text': 'Security should be disabled by default', 'category': 'usability'}
    ]
    
    print(f"📝 Generated {len(rules)} test rules")
    
    # Detect conflicts
    print("\n🔍 Detecting conflicts...")
    result = module.process({
        'operation': 'detect_conflicts',
        'params': {'rules': rules}
    })
    
    if result['status'] == 'success':
        conflicts = result['result']
        print(f"✅ Found {len(conflicts)} conflicts")
        
        # Display conflicts
        for i, conflict in enumerate(conflicts, 1):
            print(f"\n🔴 Conflict {i}:")
            print(f"   Rule 1: {conflict['rule1_text']}")
            print(f"   Rule 2: {conflict['rule2_text']}")
            print(f"   Similarity: {conflict['similarity']:.3f}")
            print(f"   Conflict Score: {conflict['conflict_score']:.3f}")
            print(f"   Severity: {conflict['severity']:.3f}")
            print(f"   Explanation: {conflict['explanation']}")
    
    else:
        print(f"❌ Error: {result.get('error', 'Unknown error')}")
    
    # Get detection statistics
    print("\n📊 Detection Statistics:")
    stats_result = module.process({
        'operation': 'get_detection_stats',
        'params': {}
    })
    
    if stats_result['status'] == 'success':
        stats = stats_result['result']
        print(f"   Similarity Threshold: {stats['similarity_threshold']}")
        print(f"   Conflict Threshold: {stats['conflict_threshold']}")
        print(f"   NLP Available: {stats['nlp_available']}")
    
    # Cleanup
    module.close()
    print("\n✅ Example completed successfully!")


if __name__ == "__main__":
    main() 