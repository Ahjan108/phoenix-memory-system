#!/usr/bin/env python3
"""
EN-01 Example 1: Basic Operations
Phoenix Memory System - Prompt Tracker

Demonstrates basic prompt tracking operations including:
- Creating prompts
- Recording outcomes
- Retrieving data
- Basic statistics
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module


def main():
    """Demonstrate basic prompt tracking operations"""
    print("🚀 EN-01 Example 1: Basic Operations")
    print("=" * 50)
    
    # Initialize the module
    print("\n1. Initializing EN-01 module...")
    module = Module()
    
    # Check health
    print("\n2. Checking module health...")
    health = module.health_check()
    print(f"   Status: {health['status']}")
    print(f"   Module: {health['module']}")
    print(f"   Version: {health['version']}")
    
    # Create a prompt
    print("\n3. Creating a test prompt...")
    create_result = module.process({
        'operation': 'create_prompt',
        'params': {
            'prompt_text': 'Write a short story about a robot learning to paint',
            'prompt_type': 'creative',
            'prompt_version': '1.0',
            'metadata': {'difficulty': 'medium', 'category': 'fiction'},
            'tags': 'creative,story,robot,art',
            'source': 'example_1'
        }
    })
    
    if create_result['status'] == 'success':
        prompt_id = create_result['result']
        print(f"   ✅ Prompt created with ID: {prompt_id}")
    else:
        print(f"   ❌ Failed to create prompt: {create_result.get('error')}")
        return
    
    # Record an outcome
    print("\n4. Recording an outcome...")
    outcome_result = module.process({
        'operation': 'record_outcome',
        'params': {
            'prompt_id': prompt_id,
            'outcome_text': 'Generated a story about a robot named Pixel who discovers painting',
            'outcome_type': 'response',
            'success_score': 0.85,
            'quality_score': 0.78,
            'response_time': 2.3,
            'metadata': {'word_count': 450, 'sentiment': 'positive'},
            'feedback': 'Good story structure and character development'
        }
    })
    
    if outcome_result['status'] == 'success':
        outcome_id = outcome_result['result']
        print(f"   ✅ Outcome recorded with ID: {outcome_id}")
    else:
        print(f"   ❌ Failed to record outcome: {outcome_result.get('error')}")
    
    # Retrieve the prompt
    print("\n5. Retrieving the prompt...")
    get_result = module.process({
        'operation': 'get_prompt',
        'params': {'prompt_id': prompt_id}
    })
    
    if get_result['status'] == 'success':
        prompt_data = get_result['result']
        print(f"   ✅ Prompt retrieved:")
        print(f"      Text: {prompt_data['prompt_text'][:50]}...")
        print(f"      Type: {prompt_data['prompt_type']}")
        print(f"      Version: {prompt_data['prompt_version']}")
        print(f"      Tags: {prompt_data['tags']}")
        print(f"      Created: {prompt_data['created_at']}")
    else:
        print(f"   ❌ Failed to retrieve prompt: {get_result.get('error')}")
    
    # Get outcomes for the prompt
    print("\n6. Retrieving outcomes...")
    outcomes_result = module.process({
        'operation': 'get_outcomes',
        'params': {'prompt_id': prompt_id, 'limit': 10}
    })
    
    if outcomes_result['status'] == 'success':
        outcomes = outcomes_result['result']
        print(f"   ✅ Found {len(outcomes)} outcomes:")
        for i, outcome in enumerate(outcomes, 1):
            print(f"      {i}. Success: {outcome['success_score']:.2f}, "
                  f"Quality: {outcome['quality_score']:.2f}, "
                  f"Time: {outcome['response_time']:.1f}s")
    else:
        print(f"   ❌ Failed to retrieve outcomes: {outcomes_result.get('error')}")
    
    # Get prompt statistics
    print("\n7. Getting prompt statistics...")
    stats_result = module.process({
        'operation': 'get_prompt_stats'
    })
    
    if stats_result['status'] == 'success':
        stats = stats_result['result']
        print(f"   ✅ Statistics:")
        print(f"      Total prompts: {stats['total_prompts']}")
        print(f"      Total outcomes: {stats['total_outcomes']}")
        print(f"      Avg success score: {stats['avg_success_score']:.2f}")
        print(f"      Avg quality score: {stats['avg_quality_score']:.2f}")
        print(f"      Avg response time: {stats['avg_response_time']:.2f}s")
    else:
        print(f"   ❌ Failed to get statistics: {stats_result.get('error')}")
    
    # Search for prompts
    print("\n8. Searching for prompts...")
    search_result = module.process({
        'operation': 'search_prompts',
        'params': {'query': 'robot', 'limit': 5}
    })
    
    if search_result['status'] == 'success':
        prompts = search_result['result']
        print(f"   ✅ Found {len(prompts)} prompts containing 'robot':")
        for i, prompt in enumerate(prompts, 1):
            print(f"      {i}. {prompt['prompt_text'][:60]}...")
    else:
        print(f"   ❌ Failed to search prompts: {search_result.get('error')}")
    
    # Record analytics
    print("\n9. Recording analytics...")
    analytics_result = module.process({
        'operation': 'record_analytics',
        'params': {
            'prompt_id': prompt_id,
            'metric_name': 'usage_count',
            'metric_value': 1,
            'metric_unit': 'count',
            'metadata': {'session': 'example_1'}
        }
    })
    
    if analytics_result['status'] == 'success':
        print(f"   ✅ Analytics recorded")
    else:
        print(f"   ❌ Failed to record analytics: {analytics_result.get('error')}")
    
    # Get analytics
    print("\n10. Retrieving analytics...")
    get_analytics_result = module.process({
        'operation': 'get_analytics',
        'params': {'prompt_id': prompt_id, 'limit': 10}
    })
    
    if get_analytics_result['status'] == 'success':
        analytics = get_analytics_result['result']
        print(f"   ✅ Found {len(analytics)} analytics records:")
        for i, record in enumerate(analytics, 1):
            print(f"      {i}. {record['metric_name']}: {record['metric_value']} "
                  f"({record['metric_unit']})")
    else:
        print(f"   ❌ Failed to retrieve analytics: {get_analytics_result.get('error')}")
    
    # Clean up
    print("\n11. Cleaning up...")
    module.close()
    print("   ✅ Module closed successfully")
    
    print("\n🎉 Example 1 completed successfully!")
    print("This demonstrates the basic operations of the EN-01 Prompt Tracker module.")


if __name__ == '__main__':
    main() 