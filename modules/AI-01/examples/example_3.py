#!/usr/bin/env python3
"""
Example 3: Performance Testing and Edge Cases
AI-01 Conflict Detector Module
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module


def main():
    """Demonstrate performance testing and edge cases"""
    print("🚀 AI-01 Conflict Detector - Example 3: Performance & Edge Cases")
    print("=" * 70)
    
    # Initialize module
    module = Module()
    print(f"✅ Module initialized: {module.name} v{module.version}")
    
    # Test edge cases
    print("\n🔍 Edge Case Testing:")
    
    # Empty rules
    print("\n📋 Empty Rules Test:")
    result = module.process({
        'operation': 'detect_conflicts',
        'params': {'rules': []}
    })
    
    if result['status'] == 'success':
        conflicts = result['result']
        print(f"   Empty rules: Found {len(conflicts)} conflicts (expected 0)")
    
    # Single rule
    print("\n📋 Single Rule Test:")
    result = module.process({
        'operation': 'detect_conflicts',
        'params': {'rules': [{'id': '1', 'text': 'Single rule', 'category': 'test'}]}
    })
    
    if result['status'] == 'success':
        conflicts = result['result']
        print(f"   Single rule: Found {len(conflicts)} conflicts (expected 0)")
    
    # Identical rules
    print("\n📋 Identical Rules Test:")
    identical_rules = [
        {'id': '1', 'text': 'Same rule', 'category': 'test'},
        {'id': '2', 'text': 'Same rule', 'category': 'test'},
        {'id': '3', 'text': 'Same rule', 'category': 'test'}
    ]
    
    result = module.process({
        'operation': 'detect_conflicts',
        'params': {'rules': identical_rules}
    })
    
    if result['status'] == 'success':
        conflicts = result['result']
        print(f"   Identical rules: Found {len(conflicts)} conflicts")
    
    # Very different rules
    print("\n📋 Very Different Rules Test:")
    different_rules = [
        {'id': '1', 'text': 'Completely different rule about apples', 'category': 'fruit'},
        {'id': '2', 'text': 'Totally unrelated rule about zebras', 'category': 'animal'},
        {'id': '3', 'text': 'Another unrelated rule about cars', 'category': 'vehicle'}
    ]
    
    result = module.process({
        'operation': 'detect_conflicts',
        'params': {'rules': different_rules}
    })
    
    if result['status'] == 'success':
        conflicts = result['result']
        print(f"   Very different rules: Found {len(conflicts)} conflicts")
    
    # Performance testing
    print("\n⚡ Performance Testing:")
    
    # Test with different rule counts
    rule_counts = [10, 25, 50, 100]
    
    for count in rule_counts:
        print(f"\n📊 Testing with {count} rules:")
        
        # Generate rules
        start_time = time.time()
        result = module.process({
            'operation': 'generate_test_rules',
            'params': {'num_rules': count}
        })
        generate_time = time.time() - start_time
        
        if result['status'] == 'success':
            rules = result['result']
            
            # Detect conflicts
            start_time = time.time()
            result = module.process({
                'operation': 'detect_conflicts',
                'params': {'rules': rules}
            })
            detect_time = time.time() - start_time
            
            if result['status'] == 'success':
                conflicts = result['result']
                total_time = generate_time + detect_time
                rules_per_second = count / total_time if total_time > 0 else 0
                
                print(f"   Generation time: {generate_time:.3f}s")
                print(f"   Detection time: {detect_time:.3f}s")
                print(f"   Total time: {total_time:.3f}s")
                print(f"   Rules per second: {rules_per_second:.1f}")
                print(f"   Conflicts found: {len(conflicts)}")
                print(f"   Conflict rate: {len(conflicts)/count*100:.1f}%")
    
    # Memory usage test
    print("\n💾 Memory Usage Test:")
    print("   Testing with large rule set...")
    
    start_time = time.time()
    result = module.process({
        'operation': 'generate_test_rules',
        'params': {'num_rules': 200}
    })
    
    if result['status'] == 'success':
        rules = result['result']
        generate_time = time.time() - start_time
        
        start_time = time.time()
        result = module.process({
            'operation': 'detect_conflicts',
            'params': {'rules': rules}
        })
        detect_time = time.time() - start_time
        
        if result['status'] == 'success':
            conflicts = result['result']
            total_time = generate_time + detect_time
            
            print(f"   Large set ({len(rules)} rules):")
            print(f"   Total time: {total_time:.3f}s")
            print(f"   Conflicts: {len(conflicts)}")
            print(f"   Performance: {len(rules)/total_time:.1f} rules/second")
    
    # Stress test with many conflicts
    print("\n🔥 Stress Test - Many Conflicts:")
    conflict_rules = []
    
    # Create many conflicting pairs
    for i in range(50):
        conflict_rules.append({
            'id': f'conflict_{i*2}',
            'text': f'Rule {i} must be enabled',
            'category': 'conflict'
        })
        conflict_rules.append({
            'id': f'conflict_{i*2+1}',
            'text': f'Rule {i} should be disabled',
            'category': 'conflict'
        })
    
    start_time = time.time()
    result = module.process({
        'operation': 'detect_conflicts',
        'params': {'rules': conflict_rules}
    })
    stress_time = time.time() - start_time
    
    if result['status'] == 'success':
        conflicts = result['result']
        print(f"   Stress test ({len(conflict_rules)} rules):")
        print(f"   Time: {stress_time:.3f}s")
        print(f"   Conflicts: {len(conflicts)}")
        print(f"   Performance: {len(conflict_rules)/stress_time:.1f} rules/second")
    
    # Configuration testing
    print("\n⚙️ Configuration Testing:")
    
    # Test different similarity thresholds
    thresholds = [0.3, 0.5, 0.7, 0.9]
    test_rules = [
        {'id': '1', 'text': 'Users must enable security', 'category': 'security'},
        {'id': '2', 'text': 'Users should disable security', 'category': 'usability'},
        {'id': '3', 'text': 'System should be fast', 'category': 'performance'},
        {'id': '4', 'text': 'System should be secure', 'category': 'security'}
    ]
    
    for threshold in thresholds:
        # Create detector with custom config
        from ai_01 import ConflictDetector
        custom_detector = ConflictDetector({
            'similarity_threshold': threshold,
            'conflict_threshold': 0.7
        })
        
        conflicts = custom_detector.detect_conflicts(test_rules)
        print(f"   Threshold {threshold}: {len(conflicts)} conflicts")
    
    # Error handling test
    print("\n🛡️ Error Handling Test:")
    
    # Test with invalid parameters
    result = module.process({
        'operation': 'detect_conflicts',
        'params': {'rules': 'invalid'}
    })
    
    if result['status'] == 'error':
        print("   ✅ Invalid parameters handled correctly")
    else:
        print("   ⚠️ Invalid parameters not handled as expected")
    
    # Test with missing parameters
    result = module.process({
        'operation': 'calculate_similarity',
        'params': {}
    })
    
    if result['status'] == 'success':
        print("   ✅ Missing parameters handled gracefully")
    else:
        print("   ⚠️ Missing parameters not handled as expected")
    
    # Test unknown operation
    result = module.process({
        'operation': 'unknown_operation',
        'params': {}
    })
    
    if result['status'] == 'error':
        print("   ✅ Unknown operation handled correctly")
    else:
        print("   ⚠️ Unknown operation not handled as expected")
    
    # Get final statistics
    print("\n📊 Final Statistics:")
    stats_result = module.process({
        'operation': 'get_detection_stats',
        'params': {}
    })
    
    if stats_result['status'] == 'success':
        stats = stats_result['result']
        print(f"   Similarity Threshold: {stats['similarity_threshold']}")
        print(f"   Conflict Threshold: {stats['conflict_threshold']}")
        print(f"   NLP Available: {stats['nlp_available']}")
        print(f"   Contradiction Patterns: {stats['contradiction_patterns']}")
    
    # Run module self-tests
    print("\n🧪 Module Self-Tests:")
    test_results = module.test()
    print(f"   Tests passed: {test_results['passed']}")
    print(f"   Tests failed: {test_results['failed']}")
    print(f"   Success rate: {test_results['passed']/(test_results['passed']+test_results['failed'])*100:.1f}%")
    
    # Cleanup
    module.close()
    print("\n✅ Performance and edge case testing completed successfully!")


if __name__ == "__main__":
    main() 