#!/usr/bin/env python3
"""
Example 1: Basic Regression Guard Usage
AI-09 Regression Guard Module - Phoenix Memory System

This example demonstrates basic usage of the regression guard:
- Initializing the module
- Generating test data
- Detecting quality regressions
- Analyzing memory quality
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module
from ai_09 import generate_test_metrics, generate_test_memory_items


def main():
    """Main example function"""
    print("🚀 AI-09 Regression Guard - Example 1: Basic Usage")
    print("=" * 60)
    
    # Initialize the module
    print("\n1. Initializing AI-09 Regression Guard...")
    module = Module()
    
    # Check health
    print("\n2. Checking module health...")
    health = module.health_check()
    print(f"   Status: {health['status']}")
    print(f"   Module: {health['module']}")
    print(f"   Version: {health['version']}")
    
    # Generate test data
    print("\n3. Generating test data...")
    result = module.process({
        'operation': 'generate_test_data',
        'params': {'num_metrics': 30, 'num_memory_items': 50}
    })
    
    if result['status'] == 'success':
        test_data = result['result']
        print(f"   Generated {test_data['num_metrics']} test metrics")
        print(f"   Generated {test_data['num_memory_items']} test memory items")
    else:
        print(f"   Error: {result.get('error', 'Unknown error')}")
        return
    
    # Analyze memory quality
    print("\n4. Analyzing memory quality...")
    test_items = generate_test_memory_items(25)
    result = module.process({
        'operation': 'analyze_memory_quality',
        'params': {'memory_items': test_items}
    })
    
    if result['status'] == 'success':
        analysis = result['result']
        print(f"   Quality Score: {analysis['quality_score']:.3f}")
        print(f"   Quality Std Dev: {analysis['quality_std']:.3f}")
        print(f"   Total Items: {analysis['total_items']}")
        print(f"   Regression Detected: {analysis['regression_detected']}")
        print(f"   Issues Found: {len(analysis['issues'])}")
        
        # Show quality distribution
        distribution = analysis['quality_distribution']
        print(f"   Quality Distribution:")
        print(f"     Excellent: {distribution['excellent']}")
        print(f"     Good: {distribution['good']}")
        print(f"     Fair: {distribution['fair']}")
        print(f"     Poor: {distribution['poor']}")
    else:
        print(f"   Error: {result.get('error', 'Unknown error')}")
    
    # Detect quality regression
    print("\n5. Detecting quality regression...")
    test_metrics = generate_test_metrics(20)
    
    # Create a regression scenario (degrading performance)
    current_metrics = {
        "accuracy": 0.75,  # Lower than historical average
        "response_time": 0.15,  # Higher than historical average
        "throughput": 850,  # Lower than historical average
        "error_rate": 0.04  # Higher than historical average
    }
    
    historical_metrics = test_metrics[:-1]  # Use all but the last as historical
    
    result = module.process({
        'operation': 'detect_quality_regression',
        'params': {
            'current_metrics': current_metrics,
            'historical_metrics': historical_metrics
        }
    })
    
    if result['status'] == 'success':
        regression = result['result']
        print(f"   Regression Detected: {regression['regression_detected']}")
        print(f"   Confidence: {regression['confidence']:.3f}")
        
        if regression['regression_detected']:
            print(f"   Regression Metrics: {regression['regression_metrics']}")
            print(f"   Z-Scores:")
            for metric, z_score in regression['z_scores'].items():
                print(f"     {metric}: {z_score:.3f}")
        else:
            print("   No significant regression detected")
    else:
        print(f"   Error: {result.get('error', 'Unknown error')}")
    
    # Track performance metrics
    print("\n6. Tracking performance metrics...")
    performance_metrics = {
        "accuracy": 0.92,
        "response_time": 0.08,
        "throughput": 1200,
        "error_rate": 0.01
    }
    
    result = module.process({
        'operation': 'track_performance_metrics',
        'params': {
            'metrics': performance_metrics,
            'category': 'example_1'
        }
    })
    
    if result['status'] == 'success':
        print("   Performance metrics tracked successfully")
    else:
        print(f"   Error: {result.get('error', 'Unknown error')}")
    
    # Get health status
    print("\n7. Getting health status...")
    result = module.process({
        'operation': 'get_health_status'
    })
    
    if result['status'] == 'success':
        health_status = result['result']
        print(f"   Status: {health_status['status']}")
        print(f"   Active Alerts: {health_status['active_alerts']}")
        print(f"   Tracked Categories: {health_status['tracked_categories']}")
        print(f"   Total Data Points: {health_status['total_data_points']}")
    else:
        print(f"   Error: {result.get('error', 'Unknown error')}")
    
    # Run self-tests
    print("\n8. Running self-tests...")
    test_results = module.test()
    print(f"   Tests Passed: {test_results['passed']}")
    print(f"   Tests Failed: {test_results['failed']}")
    print(f"   Total Tests: {test_results['total']}")
    
    # Clean up
    module.close()
    print("\n✅ Example 1 completed successfully!")
    print("\nThis example demonstrated:")
    print("  • Module initialization and health checking")
    print("  • Test data generation")
    print("  • Memory quality analysis")
    print("  • Quality regression detection")
    print("  • Performance metrics tracking")
    print("  • Health status monitoring")
    print("  • Self-test execution")


if __name__ == "__main__":
    main() 