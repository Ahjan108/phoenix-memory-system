#!/usr/bin/env python3
"""
EN-02 Example 2: Advanced User Profiling
Demonstrates advanced user profiling and pattern analysis features.
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from module import Module


def main():
    """Example 2: Advanced user profiling"""
    print("🚀 EN-02 Example 2: Advanced User Profiling")
    print("=" * 60)
    
    # Initialize the module
    module = Module()
    print(f"✅ Module initialized: {module.name} v{module.version}")
    
    # Create multiple user profiles for comparison
    print("\n👥 Creating multiple user profiles...")
    
    users = [
        {
            "user_id": "developer_001",
            "profile": {
                "name": "Alice Developer",
                "role": "senior_developer",
                "experience": "8 years",
                "preferences": {
                    "code_style": "functional",
                    "testing_approach": "tdd",
                    "architecture_preference": "microservices"
                }
            }
        },
        {
            "user_id": "manager_001", 
            "profile": {
                "name": "Bob Manager",
                "role": "team_lead",
                "experience": "12 years",
                "preferences": {
                    "decision_style": "collaborative",
                    "risk_approach": "conservative",
                    "communication_style": "detailed"
                }
            }
        },
        {
            "user_id": "designer_001",
            "profile": {
                "name": "Carol Designer",
                "role": "ux_designer", 
                "experience": "6 years",
                "preferences": {
                    "design_philosophy": "user_centered",
                    "tool_preference": "figma",
                    "workflow": "iterative"
                }
            }
        }
    ]
    
    for user in users:
        result = module.process({
            "operation": "create_profile",
            "params": {
                "user_id": user["user_id"],
                "profile_data": user["profile"]
            }
        })
        
        if result["status"] == "success":
            print(f"   ✅ Created profile for {user['profile']['name']} ({user['user_id']})")
    
    # Record diverse decision patterns for each user
    print("\n📊 Recording diverse decision patterns...")
    
    decision_scenarios = {
        "developer_001": [
            {"context": "code_architecture", "decision": "modular", "confidence": 0.9},
            {"context": "testing_strategy", "decision": "unit_first", "confidence": 0.8},
            {"context": "tech_debt", "decision": "refactor", "confidence": 0.7},
            {"context": "performance_issue", "decision": "optimize", "confidence": 0.9}
        ],
        "manager_001": [
            {"context": "team_structure", "decision": "cross_functional", "confidence": 0.8},
            {"context": "timeline_pressure", "decision": "extend_deadline", "confidence": 0.6},
            {"context": "resource_allocation", "decision": "hire_contractor", "confidence": 0.7},
            {"context": "technology_choice", "decision": "proven_tech", "confidence": 0.9}
        ],
        "designer_001": [
            {"context": "user_interface", "decision": "minimal", "confidence": 0.8},
            {"context": "user_research", "decision": "conduct_interviews", "confidence": 0.9},
            {"context": "design_system", "decision": "standardize", "confidence": 0.8},
            {"context": "accessibility", "decision": "prioritize", "confidence": 0.9}
        ]
    }
    
    for user_id, decisions in decision_scenarios.items():
        for decision in decisions:
            result = module.process({
                "operation": "record_decision",
                "params": {
                    "user_id": user_id,
                    "decision_data": decision
                }
            })
            
            if result["status"] == "success":
                print(f"   ✅ Recorded decision for {user_id}: {decision['context']} -> {decision['decision']}")
    
    # Analyze patterns for each user
    print("\n🔍 Analyzing decision patterns...")
    
    for user in users:
        user_id = user["user_id"]
        name = user["profile"]["name"]
        
        result = module.process({
            "operation": "analyze_patterns",
            "params": {"user_id": user_id}
        })
        
        if result["status"] == "success":
            patterns = result["patterns"]
            print(f"\n   👤 {name} ({user_id}):")
            print(f"      🎯 Primary decision style: {patterns['decision_style']}")
            print(f"      ⚡ Average confidence: {patterns['avg_confidence']:.2f}")
            print(f"      🔄 Consistency score: {patterns['consistency_score']:.2f}")
            print(f"      📋 Top contexts: {', '.join(patterns['top_contexts'][:3])}")
    
    # Compare users and find similarities
    print("\n🤝 Finding user similarities...")
    
    result = module.process({
        "operation": "compare_profiles",
        "params": {
            "user_ids": ["developer_001", "manager_001", "designer_001"]
        }
    })
    
    if result["status"] == "success":
        comparison = result["comparison"]
        print(f"   📊 Profile similarity matrix:")
        
        for pair, similarity in comparison["similarities"].items():
            print(f"      {pair}: {similarity:.2f}")
        
        print(f"   🔗 Common patterns: {', '.join(comparison['common_patterns'])}")
        print(f"   ⚡ Divergent areas: {', '.join(comparison['divergent_areas'])}")
    
    # Test cross-user prediction
    print("\n🔮 Testing cross-user predictions...")
    
    test_scenario = {
        "context": "project_approach",
        "factors": ["deadline: tight", "quality: high", "resources: limited"]
    }
    
    for user in users:
        user_id = user["user_id"]
        name = user["profile"]["name"]
        
        result = module.process({
            "operation": "predict_decision",
            "params": {
                "user_id": user_id,
                "scenario": test_scenario
            }
        })
        
        if result["status"] == "success":
            prediction = result["prediction"]
            print(f"   👤 {name}: {prediction['decision']} (confidence: {prediction['confidence']:.2f})")
            print(f"      💭 {prediction['reasoning']}")
    
    # Generate team dynamics analysis
    print("\n🏆 Generating team dynamics analysis...")
    
    result = module.process({
        "operation": "analyze_team_dynamics",
        "params": {
            "team_members": ["developer_001", "manager_001", "designer_001"],
            "team_name": "Product Team Alpha"
        }
    })
    
    if result["status"] == "success":
        dynamics = result["dynamics"]
        print(f"   🎯 Team cohesion score: {dynamics['cohesion_score']:.2f}")
        print(f"   ⚖️ Decision balance: {dynamics['decision_balance']}")
        print(f"   🚀 Recommended team approach: {dynamics['recommended_approach']}")
        print(f"   ⚠️ Potential conflicts: {', '.join(dynamics['potential_conflicts'])}")
        print(f"   💪 Team strengths: {', '.join(dynamics['strengths'])}")
    
    print("\n✅ Example 2 completed successfully!")


if __name__ == "__main__":
    main()