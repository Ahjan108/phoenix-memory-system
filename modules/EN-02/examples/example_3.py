#!/usr/bin/env python3
"""
EN-02 Example 3: Real-time Mirror Mode Session
Demonstrates real-time mirror mode with adaptive learning and feedback loops.
"""

import os
import sys
import time
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from module import Module


def main():
    """Example 3: Real-time mirror mode session"""
    print("🚀 EN-02 Example 3: Real-time Mirror Mode Session")
    print("=" * 60)
    
    # Initialize the module
    module = Module()
    print(f"✅ Module initialized: {module.name} v{module.version}")
    
    # Set up a user profile with learning preferences
    print("\n👤 Setting up adaptive user profile...")
    
    result = module.process({
        "operation": "create_profile",
        "params": {
            "user_id": "adaptive_user",
            "profile_data": {
                "name": "Alex Developer",
                "role": "full_stack_developer",
                "learning_style": "hands_on",
                "adaptability": "high",
                "feedback_preference": "immediate",
                "decision_contexts": [
                    "architecture_decisions",
                    "code_review",
                    "technology_adoption",
                    "performance_optimization"
                ]
            }
        }
    })
    
    if result["status"] == "success":
        print("✅ Adaptive profile created successfully")
    
    # Start an extended mirror mode session
    print("\n🪞 Starting extended mirror mode session...")
    
    result = module.process({
        "operation": "start_session",
        "params": {
            "user_id": "adaptive_user",
            "session_type": "adaptive_learning",
            "session_config": {
                "learning_enabled": True,
                "feedback_loops": True,
                "real_time_adaptation": True
            }
        }
    })
    
    if result["status"] == "success":
        session_id = result["session_id"]
        print(f"✅ Adaptive session started (ID: {session_id})")
        
        # Simulate a realistic development session with multiple decision points
        print("\n💼 Simulating realistic development session...")
        
        session_interactions = [
            {
                "stage": "Architecture Planning",
                "user_input": "We need to design a new microservice for user authentication",
                "context": "architecture_decisions"
            },
            {
                "stage": "Technology Selection",
                "user_input": "Should we use JWT tokens or session-based auth?",
                "context": "technology_adoption"
            },
            {
                "stage": "Code Review",
                "user_input": "This implementation looks clean, but I'm concerned about performance",
                "context": "code_review"
            },
            {
                "stage": "Performance Analysis",
                "user_input": "The database queries are taking too long",
                "context": "performance_optimization"
            },
            {
                "stage": "Decision Feedback",
                "user_input": "The JWT approach worked well, good suggestion",
                "context": "feedback",
                "feedback_type": "positive"
            },
            {
                "stage": "Course Correction",
                "user_input": "Actually, the caching strategy needs adjustment",
                "context": "performance_optimization"
            }
        ]
        
        for i, interaction in enumerate(session_interactions, 1):
            print(f"\n   📍 Stage {i}: {interaction['stage']}")
            print(f"   💭 User: {interaction['user_input']}")
            
            # Process the interaction
            result = module.process({
                "operation": "process_interaction",
                "params": {
                    "session_id": session_id,
                    "interaction": interaction["user_input"],
                    "context": interaction["context"],
                    "metadata": {
                        "stage": interaction["stage"],
                        "timestamp": time.time()
                    }
                }
            })
            
            if result["status"] == "success":
                response = result["response"]
                print(f"   🤖 Mirror: {response['suggestion']}")
                print(f"   🎯 Confidence: {response['confidence']:.2f}")
                print(f"   📊 Adaptation: {response.get('adaptation_note', 'None')}")
                
                # Handle feedback interactions
                if interaction.get("feedback_type"):
                    feedback_result = module.process({
                        "operation": "process_feedback",
                        "params": {
                            "session_id": session_id,
                            "feedback_type": interaction["feedback_type"],
                            "context": interaction["context"]
                        }
                    })
                    
                    if feedback_result["status"] == "success":
                        print(f"   ✅ Feedback processed: {feedback_result['learning_update']}")
            
            # Small delay to simulate real interaction timing
            time.sleep(0.1)
        
        # Get session learning analytics
        print("\n📈 Session learning analytics...")
        
        result = module.process({
            "operation": "get_session_analytics",
            "params": {"session_id": session_id}
        })
        
        if result["status"] == "success":
            analytics = result["analytics"]
            print(f"   🧠 Learning events: {analytics['learning_events']}")
            print(f"   📈 Confidence improvement: {analytics['confidence_improvement']:.2f}")
            print(f"   🎯 Accuracy score: {analytics['accuracy_score']:.2f}")
            print(f"   🔄 Adaptations made: {analytics['adaptations_count']}")
            print(f"   📋 Contexts learned: {', '.join(analytics['contexts_learned'])}")
        
        # Test the learned patterns with new scenarios
        print("\n🧪 Testing learned patterns with new scenarios...")
        
        test_scenarios = [
            {
                "context": "architecture_decisions",
                "scenario": "We need to scale our authentication service for 10x traffic"
            },
            {
                "context": "performance_optimization", 
                "scenario": "The new caching layer is causing memory issues"
            },
            {
                "context": "code_review",
                "scenario": "This code is functional but not following our style guide"
            }
        ]
        
        for scenario in test_scenarios:
            result = module.process({
                "operation": "predict_decision",
                "params": {
                    "user_id": "adaptive_user",
                    "scenario": scenario,
                    "use_session_learning": True,
                    "session_id": session_id
                }
            })
            
            if result["status"] == "success":
                prediction = result["prediction"]
                print(f"   🎯 {scenario['context']}: {prediction['decision']}")
                print(f"      📊 Enhanced confidence: {prediction['confidence']:.2f}")
                print(f"      🧠 Learning applied: {prediction.get('learning_applied', 'None')}")
        
        # End session and get final summary
        result = module.process({
            "operation": "end_session",
            "params": {"session_id": session_id}
        })
        
        if result["status"] == "success":
            summary = result["summary"]
            print(f"\n📋 Final session summary:")
            print(f"   ⏱️ Duration: {summary['duration']}")
            print(f"   💬 Total interactions: {summary['interaction_count']}")
            print(f"   🎯 Recommendations given: {summary['recommendation_count']}")
            print(f"   📈 Learning rate: {summary['learning_rate']:.2f}")
            print(f"   🏆 Session quality score: {summary['quality_score']:.2f}")
            
            # Save learned patterns to profile
            if summary.get('learned_patterns'):
                print(f"   🧠 Patterns learned and saved to profile:")
                for pattern in summary['learned_patterns'][:3]:
                    print(f"      - {pattern}")
    
    # Test profile evolution
    print("\n🔄 Testing profile evolution...")
    
    result = module.process({
        "operation": "get_profile_evolution",
        "params": {"user_id": "adaptive_user"}
    })
    
    if result["status"] == "success":
        evolution = result["evolution"]
        print(f"   📊 Profile changes: {evolution['change_count']}")
        print(f"   📈 Improvement metrics: {evolution['improvement_score']:.2f}")
        print(f"   🎯 New capabilities: {', '.join(evolution['new_capabilities'])}")
    
    print("\n✅ Example 3 completed successfully!")
    print("🎓 The mirror mode has successfully adapted to user patterns!")


if __name__ == "__main__":
    main()