#!/usr/bin/env python3
"""
EN-01 Example 2: Advanced Features
Phoenix Memory System - Prompt Tracker

Demonstrates advanced prompt tracking features including:
- Prompt versioning
- Complex analytics
- Performance optimization
- Batch operations
- Advanced search and filtering
"""

import sys
import os
import time
import json
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module


def main():
    """Demonstrate advanced prompt tracking features"""
    print("🚀 EN-01 Example 2: Advanced Features")
    print("=" * 50)
    
    # Initialize the module
    print("\n1. Initializing EN-01 module...")
    module = Module()
    
    # Create a base prompt for versioning
    print("\n2. Creating a base prompt for versioning...")
    base_prompt_text = "Write a professional email to a client about project delays"
    
    create_result = module.process({
        'operation': 'create_prompt',
        'params': {
            'prompt_text': base_prompt_text,
            'prompt_type': 'business',
            'prompt_version': '1.0',
            'metadata': {
                'category': 'communication',
                'difficulty': 'medium',
                'target_audience': 'professional'
            },
            'tags': 'business,email,communication,professional',
            'source': 'example_2'
        }
    })
    
    if create_result['status'] == 'success':
        prompt_id = create_result['result']
        print(f"   ✅ Base prompt created with ID: {prompt_id}")
    else:
        print(f"   ❌ Failed to create base prompt: {create_result.get('error')}")
        return
    
    # Create multiple versions of the prompt
    print("\n3. Creating prompt versions...")
    versions = [
        {
            'text': "Write a professional email to a client about project delays. Be empathetic and provide solutions.",
            'version': 2,
            'changes': "Added empathy and solution focus"
        },
        {
            'text': "Write a professional email to a client about project delays. Be empathetic, provide solutions, and include a timeline.",
            'version': 3,
            'changes': "Added timeline requirement"
        },
        {
            'text': "Write a professional email to a client about project delays. Be empathetic, provide solutions, include a timeline, and offer compensation options.",
            'version': 4,
            'changes': "Added compensation options"
        }
    ]
    
    for version in versions:
        result = module.process({
            'operation': 'create_prompt_version',
            'params': {
                'prompt_id': prompt_id,
                'prompt_text': version['text'],
                'version_number': version['version'],
                'changes_description': version['changes'],
                'created_by': 'example_2_user'
            }
        })
        
        if result['status'] == 'success':
            print(f"   ✅ Version {version['version']} created")
        else:
            print(f"   ❌ Failed to create version {version['version']}: {result.get('error')}")
    
    # Get all versions
    print("\n4. Retrieving all prompt versions...")
    versions_result = module.process({
        'operation': 'get_prompt_versions',
        'params': {'prompt_id': prompt_id}
    })
    
    if versions_result['status'] == 'success':
        versions_list = versions_result['result']
        print(f"   ✅ Found {len(versions_list)} versions:")
        for version in versions_list:
            print(f"      Version {version['version_number']}: {version['changes_description']}")
            print(f"         Text: {version['prompt_text'][:80]}...")
    else:
        print(f"   ❌ Failed to retrieve versions: {versions_result.get('error')}")
    
    # Record outcomes for different versions
    print("\n5. Recording outcomes for different versions...")
    outcomes_data = [
        {
            'version': 1,
            'outcome_text': 'Generated a basic email about delays',
            'success_score': 0.7,
            'quality_score': 0.6,
            'response_time': 1.8
        },
        {
            'version': 2,
            'outcome_text': 'Generated an empathetic email with solutions',
            'success_score': 0.8,
            'quality_score': 0.75,
            'response_time': 2.1
        },
        {
            'version': 3,
            'outcome_text': 'Generated a comprehensive email with timeline',
            'success_score': 0.85,
            'quality_score': 0.8,
            'response_time': 2.5
        },
        {
            'version': 4,
            'outcome_text': 'Generated a complete email with compensation options',
            'success_score': 0.9,
            'quality_score': 0.85,
            'response_time': 2.8
        }
    ]
    
    for outcome in outcomes_data:
        result = module.process({
            'operation': 'record_outcome',
            'params': {
                'prompt_id': prompt_id,
                'outcome_text': outcome['outcome_text'],
                'outcome_type': 'response',
                'success_score': outcome['success_score'],
                'quality_score': outcome['quality_score'],
                'response_time': outcome['response_time'],
                'metadata': {
                    'version_tested': outcome['version'],
                    'test_session': 'example_2'
                },
                'feedback': f'Version {outcome["version"]} performance test'
            }
        })
        
        if result['status'] == 'success':
            print(f"   ✅ Recorded outcome for version {outcome['version']}")
        else:
            print(f"   ❌ Failed to record outcome for version {outcome['version']}: {result.get('error')}")
    
    # Record comprehensive analytics
    print("\n6. Recording comprehensive analytics...")
    analytics_data = [
        {'metric_name': 'version_success_rate', 'metric_value': 0.85, 'metric_unit': 'percentage'},
        {'metric_name': 'average_response_time', 'metric_value': 2.3, 'metric_unit': 'seconds'},
        {'metric_name': 'quality_improvement', 'metric_value': 0.25, 'metric_unit': 'score'},
        {'metric_name': 'user_satisfaction', 'metric_value': 0.82, 'metric_unit': 'score'},
        {'metric_name': 'completion_rate', 'metric_value': 0.95, 'metric_unit': 'percentage'},
        {'metric_name': 'error_rate', 'metric_value': 0.05, 'metric_unit': 'percentage'},
        {'metric_name': 'revision_count', 'metric_value': 3, 'metric_unit': 'count'},
        {'metric_name': 'time_to_completion', 'metric_value': 45, 'metric_unit': 'minutes'}
    ]
    
    for analytics in analytics_data:
        result = module.process({
            'operation': 'record_analytics',
            'params': {
                'prompt_id': prompt_id,
                'metric_name': analytics['metric_name'],
                'metric_value': analytics['metric_value'],
                'metric_unit': analytics['metric_unit'],
                'metadata': {
                    'analysis_session': 'example_2',
                    'timestamp': time.time()
                }
            }
        })
        
        if result['status'] == 'success':
            print(f"   ✅ Recorded {analytics['metric_name']}: {analytics['metric_value']} {analytics['metric_unit']}")
        else:
            print(f"   ❌ Failed to record {analytics['metric_name']}: {result.get('error')}")
    
    # Advanced search and filtering
    print("\n7. Advanced search and filtering...")
    
    # Search by content
    search_result = module.process({
        'operation': 'search_prompts',
        'params': {'query': 'email', 'limit': 10}
    })
    
    if search_result['status'] == 'success':
        prompts = search_result['result']
        print(f"   ✅ Found {len(prompts)} prompts containing 'email'")
    
    # Search by type
    type_result = module.process({
        'operation': 'search_prompts',
        'params': {'prompt_type': 'business', 'limit': 10}
    })
    
    if type_result['status'] == 'success':
        prompts = type_result['result']
        print(f"   ✅ Found {len(prompts)} business prompts")
    
    # Search by tags
    tag_result = module.process({
        'operation': 'search_prompts',
        'params': {'tags': 'professional', 'limit': 10}
    })
    
    if tag_result['status'] == 'success':
        prompts = tag_result['result']
        print(f"   ✅ Found {len(prompts)} prompts tagged 'professional'")
    
    # Get analytics with filtering
    print("\n8. Getting filtered analytics...")
    
    # Get all analytics for the prompt
    analytics_result = module.process({
        'operation': 'get_analytics',
        'params': {'prompt_id': prompt_id, 'limit': 20}
    })
    
    if analytics_result['status'] == 'success':
        analytics = analytics_result['result']
        print(f"   ✅ Found {len(analytics)} analytics records:")
        
        # Group by metric type
        metrics = {}
        for record in analytics:
            metric_name = record['metric_name']
            if metric_name not in metrics:
                metrics[metric_name] = []
            metrics[metric_name].append(record['metric_value'])
        
        for metric_name, values in metrics.items():
            avg_value = sum(values) / len(values)
            print(f"      {metric_name}: {avg_value:.2f} (avg of {len(values)} records)")
    
    # Performance testing
    print("\n9. Performance testing...")
    
    # Test batch operations
    start_time = time.time()
    
    # Create multiple prompts quickly
    for i in range(10):
        module.process({
            'operation': 'create_prompt',
            'params': {
                'prompt_text': f'Performance test prompt {i+1}',
                'prompt_type': 'test',
                'prompt_version': '1.0',
                'tags': f'test,performance,{i+1}'
            }
        })
    
    end_time = time.time()
    print(f"   ✅ Created 10 prompts in {end_time - start_time:.2f} seconds")
    
    # Test statistics generation
    start_time = time.time()
    stats_result = module.process({
        'operation': 'get_prompt_stats'
    })
    end_time = time.time()
    
    if stats_result['status'] == 'success':
        print(f"   ✅ Generated statistics in {end_time - start_time:.3f} seconds")
        stats = stats_result['result']
        print(f"      Total prompts: {stats['total_prompts']}")
        print(f"      Total outcomes: {stats['total_outcomes']}")
    
    # Complex metadata handling
    print("\n10. Complex metadata handling...")
    
    complex_metadata = {
        'performance_metrics': {
            'cpu_usage': 0.15,
            'memory_usage': 0.23,
            'response_time': 2.3
        },
        'user_interaction': {
            'clicks': 5,
            'scrolls': 12,
            'time_on_page': 45
        },
        'content_analysis': {
            'sentiment': 'positive',
            'readability_score': 0.78,
            'complexity_level': 'medium'
        },
        'system_info': {
            'browser': 'Chrome',
            'os': 'macOS',
            'screen_resolution': '1920x1080'
        }
    }
    
    result = module.process({
        'operation': 'create_prompt',
        'params': {
            'prompt_text': 'Test prompt with complex metadata',
            'prompt_type': 'test',
            'prompt_version': '1.0',
            'metadata': complex_metadata,
            'tags': 'test,complex,metadata'
        }
    })
    
    if result['status'] == 'success':
        print(f"   ✅ Created prompt with complex metadata")
        
        # Retrieve and verify metadata
        prompt_id_complex = result['result']
        get_result = module.process({
            'operation': 'get_prompt',
            'params': {'prompt_id': prompt_id_complex}
        })
        
        if get_result['status'] == 'success':
            retrieved_metadata = json.loads(get_result['result']['metadata'])
            print(f"   ✅ Retrieved complex metadata successfully")
            print(f"      Performance metrics: {len(retrieved_metadata['performance_metrics'])} items")
            print(f"      User interaction: {len(retrieved_metadata['user_interaction'])} items")
            print(f"      Content analysis: {len(retrieved_metadata['content_analysis'])} items")
            print(f"      System info: {len(retrieved_metadata['system_info'])} items")
    
    # Clean up
    print("\n11. Cleaning up...")
    module.close()
    print("   ✅ Module closed successfully")
    
    print("\n🎉 Example 2 completed successfully!")
    print("This demonstrates advanced features of the EN-01 Prompt Tracker module including:")
    print("- Prompt versioning and change tracking")
    print("- Comprehensive analytics recording")
    print("- Advanced search and filtering")
    print("- Performance optimization")
    print("- Complex metadata handling")


if __name__ == '__main__':
    main() 