#!/usr/bin/env python3
"""
EN-02 Example 1: Basic Mirror Mode Usage
Demonstrates basic user profiling and decision prediction functionality.
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from module import Module


def main():
    """Example 1: Basic mirror mode usage"""
    print("🚀 EN-02 Example 1: Basic Mirror Mode Usage")
    print("=" * 60)
    
    # Initialize the module
    module = Module()
    print(f"✅ Module initialized: {module.name} v{module.version}")
    
    # Check health
    health = module.health_check()
    print(f"✅ Health status: {health['status']}")
    
    # Create a user profile
    print("\n👤 Creating user profile...")
    result = module.process({
        "operation": "create_profile",
        "params": {
            "user_id": "user_001",
            "profile_data": {
                "name": "John Doe",
                "preferences": {
                    "communication_style": "direct",
                    "decision_speed": "fast",
                    "risk_tolerance": "moderate"
                },
                "background": {
                    "role": "developer",
                    "experience": "5 years",
                    "domain": "web development"
                }
            }
        }
    })
    
    if result["status"] == "success":
        print("✅ User profile created successfully")
        profile_id = result["profile_id"]
        print(f"📋 Profile ID: {profile_id}")
    
    # Record some decision patterns
    print("\n📊 Recording decision patterns...")
    
    decisions = [
        {
            "context": "code review",
            "decision": "approve",
            "factors": ["code quality: good", "tests: present", "documentation: adequate"],
            "confidence": 0.8
        },
        {
            "context": "architecture choice",
            "decision": "microservices",
            "factors": ["scalability: high", "complexity: manageable", "team size: large"],
            "confidence": 0.9
        },
        {
            "context": "technology adoption",
            "decision": "adopt",
            "factors": ["community support: strong", "learning curve: moderate", "benefits: high"],
            "confidence": 0.7
        }
    ]
    
    for i, decision in enumerate(decisions, 1):
        result = module.process({
            "operation": "record_decision",
            "params": {
                "user_id": "user_001",
                "decision_data": decision
            }
        })
        
        if result["status"] == "success":
            print(f"   ✅ Decision {i} recorded (ID: {result['decision_id']})")
    
    # Make predictions based on the profile
    print("\n🔮 Making decision predictions...")
    
    prediction_scenarios = [
        {
            "context": "code review",
            "factors": ["code quality: excellent", "tests: comprehensive", "documentation: detailed"]
        },
        {
            "context": "architecture choice", 
            "factors": ["scalability: medium", "complexity: high", "team size: small"]
        },
        {
            "context": "technology adoption",
            "factors": ["community support: limited", "learning curve: steep", "benefits: moderate"]
        }
    ]
    
    for i, scenario in enumerate(prediction_scenarios, 1):
        result = module.process({
            "operation": "predict_decision",
            "params": {
                "user_id": "user_001",
                "scenario": scenario
            }
        })
        
        if result["status"] == "success":
            prediction = result["prediction"]
            print(f"   🎯 Scenario {i}: {scenario['context']}")
            print(f"      Predicted decision: {prediction['decision']}")
            print(f"      Confidence: {prediction['confidence']:.2f}")
            print(f"      Reasoning: {prediction['reasoning']}")
    
    # Get user profile analytics
    print("\n📈 Getting profile analytics...")
    result = module.process({
        "operation": "get_analytics",
        "params": {"user_id": "user_001"}
    })
    
    if result["status"] == "success":
        analytics = result["analytics"]
        print(f"   📊 Total decisions recorded: {analytics['total_decisions']}")
        print(f"   📊 Average confidence: {analytics['avg_confidence']:.2f}")
        print(f"   📊 Most common context: {analytics['most_common_context']}")
        print(f"   📊 Decision patterns: {len(analytics['patterns'])} identified")
    
    # Test mirror mode session
    print("\n🪞 Starting mirror mode session...")
    result = module.process({
        "operation": "start_session",
        "params": {
            "user_id": "user_001",
            "session_type": "decision_support"
        }
    })
    
    if result["status"] == "success":
        session_id = result["session_id"]
        print(f"✅ Mirror session started (ID: {session_id})")
        
        # Simulate some session interactions
        interactions = [
            "I'm considering adopting a new framework",
            "The team is small but experienced",
            "We need to deliver quickly but maintain quality"
        ]
        
        for interaction in interactions:
            result = module.process({
                "operation": "process_interaction",
                "params": {
                    "session_id": session_id,
                    "interaction": interaction
                }
            })
            
            if result["status"] == "success":
                response = result["response"]
                print(f"   💭 User: {interaction}")
                print(f"   🤖 Mirror: {response['suggestion']}")
                print(f"   🎯 Confidence: {response['confidence']:.2f}")
        
        # End session
        result = module.process({
            "operation": "end_session",
            "params": {"session_id": session_id}
        })
        
        if result["status"] == "success":
            summary = result["summary"]
            print(f"\n📋 Session summary:")
            print(f"   - Duration: {summary['duration']}")
            print(f"   - Interactions: {summary['interaction_count']}")
            print(f"   - Recommendations given: {summary['recommendation_count']}")
    
    # Close module
    module.close()
    print("\n✅ Example 1 completed successfully!")


if __name__ == "__main__":
    main()