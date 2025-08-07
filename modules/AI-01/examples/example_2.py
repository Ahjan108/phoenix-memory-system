#!/usr/bin/env python3
"""
Example 2: Advanced Conflict Analysis
AI-01 Conflict Detector Module
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module


def main():
    """Demonstrate advanced conflict analysis"""
    print("🚀 AI-01 Conflict Detector - Example 2: Advanced Analysis")
    print("=" * 60)
    
    # Initialize module
    module = Module()
    print(f"✅ Module initialized: {module.name} v{module.version}")
    
    # Test different types of contradictions
    print("\n📋 Testing different types of contradictions...")
    
    # Logical contradictions
    print("\n🔍 Logical Contradictions:")
    logical_rules = [
        {'id': 'logical_1', 'text': 'Users must always enable security', 'category': 'security'},
        {'id': 'logical_2', 'text': 'Users should never enable security', 'category': 'usability'},
        {'id': 'logical_3', 'text': 'System must require authentication', 'category': 'security'},
        {'id': 'logical_4', 'text': 'System should not require authentication', 'category': 'convenience'}
    ]
    
    result = module.process({
        'operation': 'detect_conflicts',
        'params': {'rules': logical_rules}
    })
    
    if result['status'] == 'success':
        conflicts = result['result']
        print(f"   Found {len(conflicts)} logical conflicts")
        for conflict in conflicts:
            print(f"   - {conflict['rule1_text']} vs {conflict['rule2_text']}")
    
    # Semantic contradictions
    print("\n🔍 Semantic Contradictions:")
    semantic_rules = [
        {'id': 'semantic_1', 'text': 'Increase system performance', 'category': 'performance'},
        {'id': 'semantic_2', 'text': 'Decrease system performance', 'category': 'efficiency'},
        {'id': 'semantic_3', 'text': 'Add more features', 'category': 'functionality'},
        {'id': 'semantic_4', 'text': 'Remove unnecessary features', 'category': 'simplicity'}
    ]
    
    result = module.process({
        'operation': 'detect_conflicts',
        'params': {'rules': semantic_rules}
    })
    
    if result['status'] == 'success':
        conflicts = result['result']
        print(f"   Found {len(conflicts)} semantic conflicts")
        for conflict in conflicts:
            print(f"   - {conflict['rule1_text']} vs {conflict['rule2_text']}")
    
    # Structural contradictions
    print("\n🔍 Structural Contradictions:")
    structural_rules = [
        {'id': 'structural_1', 'text': 'Must have complex password requirements', 'category': 'security'},
        {'id': 'structural_2', 'text': 'Should have simple password requirements', 'category': 'usability'},
        {'id': 'structural_3', 'text': 'Must require admin approval for changes', 'category': 'control'},
        {'id': 'structural_4', 'text': 'Should allow users to make changes freely', 'category': 'autonomy'}
    ]
    
    result = module.process({
        'operation': 'detect_conflicts',
        'params': {'rules': structural_rules}
    })
    
    if result['status'] == 'success':
        conflicts = result['result']
        print(f"   Found {len(conflicts)} structural conflicts")
        for conflict in conflicts:
            print(f"   - {conflict['rule1_text']} vs {conflict['rule2_text']}")
    
    # Test similarity calculation
    print("\n🔍 Similarity Analysis:")
    test_pairs = [
        ("Users must enable notifications", "Users should enable notifications"),
        ("System must be fast", "System should be slow"),
        ("Security is important", "Performance is important"),
        ("Always backup data", "Never backup data")
    ]
    
    for text1, text2 in test_pairs:
        result = module.process({
            'operation': 'calculate_similarity',
            'params': {'text1': text1, 'text2': text2}
        })
        
        if result['status'] == 'success':
            similarity = result['result']['similarity']
            print(f"   '{text1}' vs '{text2}': {similarity:.3f}")
    
    # Test rule pair analysis
    print("\n🔍 Rule Pair Analysis:")
    rule_pairs = [
        (
            {'id': 'pair1_a', 'text': 'Must enable encryption', 'category': 'security'},
            {'id': 'pair1_b', 'text': 'Should disable encryption', 'category': 'performance'}
        ),
        (
            {'id': 'pair2_a', 'text': 'Always require login', 'category': 'security'},
            {'id': 'pair2_b', 'text': 'Never require login', 'category': 'convenience'}
        ),
        (
            {'id': 'pair3_a', 'text': 'System should be user-friendly', 'category': 'ux'},
            {'id': 'pair3_b', 'text': 'System should be secure', 'category': 'security'}
        )
    ]
    
    for rule1, rule2 in rule_pairs:
        result = module.process({
            'operation': 'analyze_rule_pair',
            'params': {'rule1': rule1, 'rule2': rule2}
        })
        
        if result['status'] == 'success':
            conflict = result['result']
            if conflict:
                print(f"   CONFLICT: '{rule1['text']}' vs '{rule2['text']}'")
                print(f"     Score: {conflict['conflict_score']:.3f}, Severity: {conflict['severity']:.3f}")
            else:
                print(f"   NO CONFLICT: '{rule1['text']}' vs '{rule2['text']}'")
    
    # Generate and test with random rules
    print("\n🔍 Testing with Generated Rules:")
    result = module.process({
        'operation': 'generate_test_rules',
        'params': {'num_rules': 15}
    })
    
    if result['status'] == 'success':
        generated_rules = result['result']
        print(f"   Generated {len(generated_rules)} test rules")
        
        # Detect conflicts in generated rules
        result = module.process({
            'operation': 'detect_conflicts',
            'params': {'rules': generated_rules}
        })
        
        if result['status'] == 'success':
            conflicts = result['result']
            print(f"   Found {len(conflicts)} conflicts in generated rules")
            
            # Show top 3 conflicts by severity
            top_conflicts = sorted(conflicts, key=lambda x: x['severity'], reverse=True)[:3]
            for i, conflict in enumerate(top_conflicts, 1):
                print(f"   Top {i}: {conflict['rule1_text']} vs {conflict['rule2_text']} (severity: {conflict['severity']:.3f})")
    
    # Cleanup
    module.close()
    print("\n✅ Advanced analysis completed successfully!")


if __name__ == "__main__":
    main() 