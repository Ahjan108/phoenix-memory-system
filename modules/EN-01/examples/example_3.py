#!/usr/bin/env python3
"""
EN-01 Example 3: Real-World Patterns
Phoenix Memory System - Prompt Tracker

Demonstrates real-world usage patterns including:
- A/B testing scenarios
- Performance monitoring
- Quality assurance workflows
- Data analysis and reporting
- Integration patterns
"""

import sys
import os
import time
import json
import random
from datetime import datetime, timedelta
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module


def simulate_ab_testing(module):
    """Simulate A/B testing scenario"""
    print("\n🔬 A/B Testing Scenario")
    print("-" * 30)
    
    # Create two versions of a prompt for A/B testing
    prompt_a = "Write a compelling product description for a wireless headphones"
    prompt_b = "Create an engaging product description for wireless headphones that highlights sound quality and comfort"
    
    # Create prompts
    prompt_a_id = module.process({
        'operation': 'create_prompt',
        'params': {
            'prompt_text': prompt_a,
            'prompt_type': 'marketing',
            'prompt_version': 'A',
            'metadata': {'test_type': 'ab_test', 'variant': 'A'},
            'tags': 'marketing,product,ab_test',
            'source': 'example_3'
        }
    })['result']
    
    prompt_b_id = module.process({
        'operation': 'create_prompt',
        'params': {
            'prompt_text': prompt_b,
            'prompt_type': 'marketing',
            'prompt_version': 'B',
            'metadata': {'test_type': 'ab_test', 'variant': 'B'},
            'tags': 'marketing,product,ab_test',
            'source': 'example_3'
        }
    })['result']
    
    # Simulate user interactions and record outcomes
    outcomes_a = []
    outcomes_b = []
    
    for i in range(50):  # 50 users for each variant
        # Variant A outcomes
        success_a = random.uniform(0.6, 0.9)
        quality_a = random.uniform(0.5, 0.8)
        response_time_a = random.uniform(1.5, 3.0)
        
        module.process({
            'operation': 'record_outcome',
            'params': {
                'prompt_id': prompt_a_id,
                'outcome_text': f'Generated product description for user {i+1}',
                'outcome_type': 'response',
                'success_score': success_a,
                'quality_score': quality_a,
                'response_time': response_time_a,
                'metadata': {'user_id': f'user_{i+1}', 'variant': 'A'},
                'feedback': f'User {i+1} feedback for variant A'
            }
        })
        outcomes_a.append({'success': success_a, 'quality': quality_a, 'time': response_time_a})
        
        # Variant B outcomes
        success_b = random.uniform(0.7, 0.95)  # Slightly better
        quality_b = random.uniform(0.6, 0.85)  # Slightly better
        response_time_b = random.uniform(1.8, 3.2)
        
        module.process({
            'operation': 'record_outcome',
            'params': {
                'prompt_id': prompt_b_id,
                'outcome_text': f'Generated product description for user {i+1}',
                'outcome_type': 'response',
                'success_score': success_b,
                'quality_score': quality_b,
                'response_time': response_time_b,
                'metadata': {'user_id': f'user_{i+1}', 'variant': 'B'},
                'feedback': f'User {i+1} feedback for variant B'
            }
        })
        outcomes_b.append({'success': success_b, 'quality': quality_b, 'time': response_time_b})
    
    # Analyze results
    avg_success_a = sum(o['success'] for o in outcomes_a) / len(outcomes_a)
    avg_success_b = sum(o['success'] for o in outcomes_b) / len(outcomes_b)
    avg_quality_a = sum(o['quality'] for o in outcomes_a) / len(outcomes_a)
    avg_quality_b = sum(o['quality'] for o in outcomes_b) / len(outcomes_b)
    
    print(f"   📊 A/B Test Results:")
    print(f"      Variant A - Success: {avg_success_a:.3f}, Quality: {avg_quality_a:.3f}")
    print(f"      Variant B - Success: {avg_success_b:.3f}, Quality: {avg_quality_b:.3f}")
    print(f"      Improvement: Success +{(avg_success_b - avg_success_a):.3f}, Quality +{(avg_quality_b - avg_quality_a):.3f}")
    
    # Record analytics
    module.process({
        'operation': 'record_analytics',
        'params': {
            'prompt_id': prompt_a_id,
            'metric_name': 'ab_test_success_rate',
            'metric_value': avg_success_a,
            'metric_unit': 'percentage',
            'metadata': {'test_type': 'ab_test', 'variant': 'A'}
        }
    })
    
    module.process({
        'operation': 'record_analytics',
        'params': {
            'prompt_id': prompt_b_id,
            'metric_name': 'ab_test_success_rate',
            'metric_value': avg_success_b,
            'metric_unit': 'percentage',
            'metadata': {'test_type': 'ab_test', 'variant': 'B'}
        }
    })


def simulate_performance_monitoring(module):
    """Simulate performance monitoring scenario"""
    print("\n📈 Performance Monitoring Scenario")
    print("-" * 35)
    
    # Create a prompt for performance monitoring
    prompt_id = module.process({
        'operation': 'create_prompt',
        'params': {
            'prompt_text': 'Generate a comprehensive business report',
            'prompt_type': 'business',
            'prompt_version': '1.0',
            'metadata': {'monitoring': True, 'critical': True},
            'tags': 'business,report,monitoring',
            'source': 'example_3'
        }
    })['result']
    
    # Simulate performance over time
    performance_metrics = []
    
    for day in range(7):  # 7 days of monitoring
        for hour in range(24):  # 24 hours per day
            # Simulate varying performance based on time
            base_performance = 0.8
            time_factor = 1.0 + 0.2 * math.sin(hour / 24 * 2 * math.pi)  # Daily cycle
            day_factor = 1.0 + 0.1 * math.sin(day / 7 * 2 * math.pi)     # Weekly cycle
            
            success_rate = min(1.0, base_performance * time_factor * day_factor + random.uniform(-0.1, 0.1))
            response_time = 2.0 + random.uniform(-0.5, 0.5)
            
            # Record outcome
            module.process({
                'operation': 'record_outcome',
                'params': {
                    'prompt_id': prompt_id,
                    'outcome_text': f'Generated business report for day {day+1}, hour {hour}',
                    'outcome_type': 'response',
                    'success_score': success_rate,
                    'quality_score': success_rate * 0.9,
                    'response_time': response_time,
                    'metadata': {
                        'day': day + 1,
                        'hour': hour,
                        'timestamp': datetime.now() - timedelta(days=6-day, hours=23-hour)
                    }
                }
            })
            
            performance_metrics.append({
                'day': day + 1,
                'hour': hour,
                'success': success_rate,
                'response_time': response_time
            })
    
    # Record performance analytics
    avg_success = sum(m['success'] for m in performance_metrics) / len(performance_metrics)
    avg_response_time = sum(m['response_time'] for m in performance_metrics) / len(performance_metrics)
    
    module.process({
        'operation': 'record_analytics',
        'params': {
            'prompt_id': prompt_id,
            'metric_name': 'weekly_avg_success',
            'metric_value': avg_success,
            'metric_unit': 'percentage'
        }
    })
    
    module.process({
        'operation': 'record_analytics',
        'params': {
            'prompt_id': prompt_id,
            'metric_name': 'weekly_avg_response_time',
            'metric_value': avg_response_time,
            'metric_unit': 'seconds'
        }
    })
    
    print(f"   📊 Performance Monitoring Results:")
    print(f"      Average Success Rate: {avg_success:.3f}")
    print(f"      Average Response Time: {avg_response_time:.2f}s")
    print(f"      Total Measurements: {len(performance_metrics)}")


def simulate_quality_assurance(module):
    """Simulate quality assurance workflow"""
    print("\n🔍 Quality Assurance Workflow")
    print("-" * 30)
    
    # Create prompts for QA testing
    qa_prompts = [
        {
            'text': 'Write a technical documentation for API endpoints',
            'type': 'technical',
            'expected_quality': 0.85
        },
        {
            'text': 'Create a user-friendly error message',
            'type': 'user_experience',
            'expected_quality': 0.9
        },
        {
            'text': 'Generate a marketing email subject line',
            'type': 'marketing',
            'expected_quality': 0.75
        }
    ]
    
    qa_results = []
    
    for i, prompt_data in enumerate(qa_prompts):
        # Create prompt
        prompt_id = module.process({
            'operation': 'create_prompt',
            'params': {
                'prompt_text': prompt_data['text'],
                'prompt_type': prompt_data['type'],
                'prompt_version': '1.0',
                'metadata': {'qa_test': True, 'expected_quality': prompt_data['expected_quality']},
                'tags': f'qa,{prompt_data["type"]}',
                'source': 'example_3'
            }
        })['result']
        
        # Simulate multiple QA tests
        test_results = []
        for test_num in range(10):
            # Simulate quality score based on expected quality
            base_quality = prompt_data['expected_quality']
            quality_variance = random.uniform(-0.1, 0.1)
            actual_quality = max(0.0, min(1.0, base_quality + quality_variance))
            
            success_score = actual_quality * 0.95  # Success slightly lower than quality
            response_time = 1.5 + random.uniform(-0.3, 0.3)
            
            # Record outcome
            module.process({
                'operation': 'record_outcome',
                'params': {
                    'prompt_id': prompt_id,
                    'outcome_text': f'QA test {test_num+1} result for {prompt_data["type"]} prompt',
                    'outcome_type': 'response',
                    'success_score': success_score,
                    'quality_score': actual_quality,
                    'response_time': response_time,
                    'metadata': {
                        'qa_test': True,
                        'test_number': test_num + 1,
                        'expected_quality': prompt_data['expected_quality']
                    },
                    'feedback': f'QA test {test_num+1} feedback'
                }
            })
            
            test_results.append({
                'test_num': test_num + 1,
                'quality': actual_quality,
                'success': success_score,
                'response_time': response_time
            })
        
        # Calculate QA metrics
        avg_quality = sum(r['quality'] for r in test_results) / len(test_results)
        avg_success = sum(r['success'] for r in test_results) / len(test_results)
        quality_variance = sum((r['quality'] - avg_quality) ** 2 for r in test_results) / len(test_results)
        
        qa_results.append({
            'prompt_type': prompt_data['type'],
            'avg_quality': avg_quality,
            'avg_success': avg_success,
            'quality_variance': quality_variance,
            'expected_quality': prompt_data['expected_quality'],
            'passed': avg_quality >= prompt_data['expected_quality'] * 0.9  # 90% threshold
        })
        
        # Record QA analytics
        module.process({
            'operation': 'record_analytics',
            'params': {
                'prompt_id': prompt_id,
                'metric_name': 'qa_avg_quality',
                'metric_value': avg_quality,
                'metric_unit': 'score'
            }
        })
        
        module.process({
            'operation': 'record_analytics',
            'params': {
                'prompt_id': prompt_id,
                'metric_name': 'qa_quality_variance',
                'metric_value': quality_variance,
                'metric_unit': 'variance'
            }
        })
    
    # Report QA results
    print(f"   📊 QA Test Results:")
    for result in qa_results:
        status = "✅ PASS" if result['passed'] else "❌ FAIL"
        print(f"      {result['prompt_type']}: {status}")
        print(f"         Quality: {result['avg_quality']:.3f} (expected: {result['expected_quality']:.3f})")
        print(f"         Variance: {result['quality_variance']:.3f}")
    
    passed_count = sum(1 for r in qa_results if r['passed'])
    print(f"      Overall: {passed_count}/{len(qa_results)} prompts passed QA")


def simulate_data_analysis(module):
    """Simulate data analysis and reporting"""
    print("\n📊 Data Analysis and Reporting")
    print("-" * 35)
    
    # Generate comprehensive test data
    print("   Generating test data for analysis...")
    module.process({
        'operation': 'generate_test_data',
        'params': {'num_prompts': 100}
    })
    
    # Get comprehensive statistics
    stats_result = module.process({
        'operation': 'get_prompt_stats'
    })
    
    if stats_result['status'] == 'success':
        stats = stats_result['result']
        
        print(f"   📈 Comprehensive Statistics:")
        print(f"      Total Prompts: {stats['total_prompts']}")
        print(f"      Total Outcomes: {stats['total_outcomes']}")
        print(f"      Average Success Score: {stats['avg_success_score']:.3f}")
        print(f"      Average Quality Score: {stats['avg_quality_score']:.3f}")
        print(f"      Average Response Time: {stats['avg_response_time']:.2f}s")
        print(f"      Prompts Last 24h: {stats['prompts_last_24h']}")
        print(f"      Outcomes Last 24h: {stats['outcomes_last_24h']}")
        
        # Analyze prompts by type
        if 'prompts_by_type' in stats:
            print(f"      Prompts by Type:")
            for prompt_type, count in stats['prompts_by_type'].items():
                print(f"         {prompt_type}: {count}")
    
    # Search for patterns
    print(f"   🔍 Pattern Analysis:")
    
    # Search for high-performing prompts
    high_perf_result = module.process({
        'operation': 'search_prompts',
        'params': {'query': 'success', 'limit': 5}
    })
    
    if high_perf_result['status'] == 'success':
        high_perf_prompts = high_perf_result['result']
        print(f"      High-performance prompts: {len(high_perf_prompts)} found")
    
    # Get analytics for trend analysis
    analytics_result = module.process({
        'operation': 'get_analytics',
        'params': {'limit': 50}
    })
    
    if analytics_result['status'] == 'success':
        analytics = analytics_result['result']
        
        # Group by metric type
        metric_groups = {}
        for record in analytics:
            metric_name = record['metric_name']
            if metric_name not in metric_groups:
                metric_groups[metric_name] = []
            metric_groups[metric_name].append(record['metric_value'])
        
        print(f"      Analytics Summary:")
        for metric_name, values in metric_groups.items():
            avg_value = sum(values) / len(values)
            min_value = min(values)
            max_value = max(values)
            print(f"         {metric_name}: avg={avg_value:.2f}, min={min_value:.2f}, max={max_value:.2f}")


def main():
    """Demonstrate real-world usage patterns"""
    print("🚀 EN-01 Example 3: Real-World Patterns")
    print("=" * 50)
    
    # Initialize the module
    print("\n1. Initializing EN-01 module...")
    module = Module()
    
    # Check health
    health = module.health_check()
    print(f"   Status: {health['status']}")
    
    # Run real-world scenarios
    simulate_ab_testing(module)
    simulate_performance_monitoring(module)
    simulate_quality_assurance(module)
    simulate_data_analysis(module)
    
    # Integration pattern demonstration
    print("\n🔗 Integration Pattern Demonstration")
    print("-" * 40)
    
    # Simulate integration with external system
    print("   Simulating integration with external monitoring system...")
    
    # Create a prompt for integration testing
    integration_prompt_id = module.process({
        'operation': 'create_prompt',
        'params': {
            'prompt_text': 'Generate a system status report',
            'prompt_type': 'system',
            'prompt_version': '1.0',
            'metadata': {
                'integration': True,
                'external_system': 'monitoring_dashboard',
                'api_version': 'v2.1'
            },
            'tags': 'system,integration,monitoring',
            'source': 'external_system'
        }
    })['result']
    
    # Simulate external system calling the module
    for i in range(5):
        # External system records an outcome
        module.process({
            'operation': 'record_outcome',
            'params': {
                'prompt_id': integration_prompt_id,
                'outcome_text': f'System status report {i+1} generated',
                'outcome_type': 'response',
                'success_score': 0.9 + random.uniform(-0.1, 0.1),
                'quality_score': 0.85 + random.uniform(-0.1, 0.1),
                'response_time': 1.2 + random.uniform(-0.2, 0.2),
                'metadata': {
                    'external_system': 'monitoring_dashboard',
                    'request_id': f'req_{i+1:03d}',
                    'timestamp': datetime.now().isoformat()
                },
                'feedback': f'External system feedback {i+1}'
            }
        })
    
    # External system retrieves analytics
    analytics_result = module.process({
        'operation': 'get_analytics',
        'params': {'prompt_id': integration_prompt_id, 'limit': 10}
    })
    
    if analytics_result['status'] == 'success':
        print(f"   ✅ Integration successful - {len(analytics_result['result'])} analytics records retrieved")
    
    # Clean up
    print("\n11. Cleaning up...")
    module.close()
    print("   ✅ Module closed successfully")
    
    print("\n🎉 Example 3 completed successfully!")
    print("This demonstrates real-world patterns including:")
    print("- A/B testing scenarios with statistical analysis")
    print("- Performance monitoring with time-series data")
    print("- Quality assurance workflows with pass/fail criteria")
    print("- Data analysis and reporting capabilities")
    print("- Integration patterns with external systems")


if __name__ == '__main__':
    import math
    main() 