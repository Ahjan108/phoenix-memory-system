#!/usr/bin/env python3
"""
Example 2: Advanced Regression Guard Features
AI-09 Regression Guard Module - Phoenix Memory System

This example demonstrates advanced features:
- Continuous performance monitoring
- Multiple regression scenarios
- Quality trend analysis
- Alert management
"""

import sys
import os
import time
import random
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module
from ai_09 import generate_test_metrics, generate_test_memory_items


def simulate_performance_degradation():
    """Simulate gradual performance degradation"""
    base_metrics = {
        "accuracy": 0.95,
        "response_time": 0.08,
        "throughput": 1200,
        "error_rate": 0.01
    }
    
    # Simulate degradation over time
    degradation_factor = 1.0 - (random.random() * 0.3)  # 0-30% degradation
    
    degraded_metrics = {
        "accuracy": base_metrics["accuracy"] * degradation_factor,
        "response_time": base_metrics["response_time"] * (1 + random.random() * 0.5),
        "throughput": base_metrics["throughput"] * degradation_factor,
        "error_rate": base_metrics["error_rate"] * (1 + random.random() * 2)
    }
    
    return degraded_metrics


def create_memory_items_with_issues():
    """Create memory items with various quality issues"""
    items = []
    
    # High quality items
    for i in range(10):
        items.append({
            "id": i + 1,
            "content": f"This is a comprehensive memory item {i+1} with detailed information and proper formatting for quality analysis",
            "type": "fact",
            "confidence": 0.9 + random.random() * 0.1,
            "source": "verified_expert",
            "tags": "important,reference,verified,quality",
            "created_at": "2024-01-01T10:00:00Z"
        })
    
    # Medium quality items
    for i in range(15):
        items.append({
            "id": i + 11,
            "content": f"Memory item {i+11} with moderate content quality and some useful information",
            "type": "insight",
            "confidence": 0.7 + random.random() * 0.2,
            "source": "user_generated",
            "tags": "insight,moderate",
            "created_at": "2024-01-01T11:00:00Z"
        })
    
    # Low quality items with issues
    problematic_items = [
        {
            "id": 26,
            "content": "Short",  # Insufficient content
            "type": "experience",
            "confidence": 0.3,
            "source": "unknown",
            "tags": "",
            "created_at": "2024-01-01T12:00:00Z"
        },
        {
            "id": 27,
            "content": "This item has some content but lacks proper structure and detail",
            "type": "invalid_type",  # Invalid type
            "confidence": 0.4,
            "source": "user_input",
            "tags": "poor",
            "created_at": "2024-01-01T13:00:00Z"
        },
        {
            "id": 28,
            "content": "A memory item with very low confidence and questionable reliability",
            "type": "rule",
            "confidence": 0.2,  # Very low confidence
            "source": "unverified",
            "tags": "low_confidence",
            "created_at": "2024-01-01T14:00:00Z"
        }
    ]
    
    items.extend(problematic_items)
    return items


def main():
    """Main example function"""
    print("🚀 AI-09 Regression Guard - Example 2: Advanced Features")
    print("=" * 65)
    
    # Initialize the module
    print("\n1. Initializing AI-09 Regression Guard...")
    module = Module()
    
    # Check initial health
    print("\n2. Initial health check...")
    health = module.health_check()
    print(f"   Status: {health['status']}")
    print(f"   Module: {health['module']} v{health['version']}")
    
    # Simulate continuous performance monitoring
    print("\n3. Simulating continuous performance monitoring...")
    monitoring_categories = ["api_performance", "database_performance", "user_experience"]
    
    for category in monitoring_categories:
        print(f"\n   Monitoring category: {category}")
        
        # Track baseline performance
        baseline_metrics = {
            "accuracy": 0.95,
            "response_time": 0.08,
            "throughput": 1200,
            "error_rate": 0.01
        }
        
        result = module.process({
            'operation': 'track_performance_metrics',
            'params': {
                'metrics': baseline_metrics,
                'category': category
            }
        })
        
        if result['status'] == 'success':
            print(f"     Baseline metrics tracked")
        
        # Simulate performance over time with potential degradation
        for i in range(5):
            time.sleep(0.1)  # Simulate time passing
            
            # Simulate current metrics (with potential degradation)
            current_metrics = simulate_performance_degradation()
            
            result = module.process({
                'operation': 'track_performance_metrics',
                'params': {
                    'metrics': current_metrics,
                    'category': category
                }
            })
            
            if result['status'] == 'success':
                print(f"     Time {i+1}: Metrics tracked")
    
    # Analyze memory quality with mixed quality items
    print("\n4. Analyzing memory quality with mixed quality items...")
    mixed_items = create_memory_items_with_issues()
    
    result = module.process({
        'operation': 'analyze_memory_quality',
        'params': {'memory_items': mixed_items}
    })
    
    if result['status'] == 'success':
        analysis = result['result']
        print(f"   Quality Score: {analysis['quality_score']:.3f}")
        print(f"   Quality Std Dev: {analysis['quality_std']:.3f}")
        print(f"   Total Items: {analysis['total_items']}")
        print(f"   Regression Detected: {analysis['regression_detected']}")
        print(f"   Issues Found: {len(analysis['issues'])}")
        
        # Show detailed quality distribution
        distribution = analysis['quality_distribution']
        print(f"   Quality Distribution:")
        print(f"     Excellent (≥0.9): {distribution['excellent']}")
        print(f"     Good (0.7-0.9): {distribution['good']}")
        print(f"     Fair (0.5-0.7): {distribution['fair']}")
        print(f"     Poor (<0.5): {distribution['poor']}")
        
        # Show specific issues
        if analysis['issues']:
            print(f"   Specific Issues:")
            issue_counts = {}
            for issue in analysis['issues']:
                issue_counts[issue] = issue_counts.get(issue, 0) + 1
            
            for issue, count in issue_counts.items():
                print(f"     {issue}: {count} occurrences")
    else:
        print(f"   Error: {result.get('error', 'Unknown error')}")
    
    # Test multiple regression scenarios
    print("\n5. Testing multiple regression scenarios...")
    
    scenarios = [
        {
            "name": "Sudden Performance Drop",
            "current": {
                "accuracy": 0.6,  # Significant drop
                "response_time": 0.25,  # Much slower
                "throughput": 600,  # Half capacity
                "error_rate": 0.08  # High error rate
            }
        },
        {
            "name": "Gradual Degradation",
            "current": {
                "accuracy": 0.82,  # Moderate drop
                "response_time": 0.12,  # Slightly slower
                "throughput": 1000,  # Some degradation
                "error_rate": 0.03  # Increased errors
            }
        },
        {
            "name": "Stable Performance",
            "current": {
                "accuracy": 0.94,  # Good performance
                "response_time": 0.09,  # Normal response time
                "throughput": 1150,  # Good throughput
                "error_rate": 0.012  # Low error rate
            }
        }
    ]
    
    # Generate historical baseline
    historical_metrics = generate_test_metrics(25)
    
    for scenario in scenarios:
        print(f"\n   Testing: {scenario['name']}")
        
        result = module.process({
            'operation': 'detect_quality_regression',
            'params': {
                'current_metrics': scenario['current'],
                'historical_metrics': historical_metrics
            }
        })
        
        if result['status'] == 'success':
            regression = result['result']
            print(f"     Regression Detected: {regression['regression_detected']}")
            print(f"     Confidence: {regression['confidence']:.3f}")
            
            if regression['regression_detected']:
                print(f"     Affected Metrics: {regression['regression_metrics']}")
                print(f"     Z-Scores:")
                for metric, z_score in regression['z_scores'].items():
                    severity = "HIGH" if abs(z_score) > 2 else "MEDIUM" if abs(z_score) > 1 else "LOW"
                    print(f"       {metric}: {z_score:.3f} ({severity})")
            else:
                print("     ✅ No significant regression detected")
        else:
            print(f"     Error: {result.get('error', 'Unknown error')}")
    
    # Test edge cases
    print("\n6. Testing edge cases...")
    
    # Test with insufficient data
    print("   Testing with insufficient historical data...")
    result = module.process({
        'operation': 'detect_quality_regression',
        'params': {
            'current_metrics': {'accuracy': 0.9},
            'historical_metrics': []  # Empty historical data
        }
    })
    
    if result['status'] == 'success':
        regression = result['result']
        print(f"     Result: {regression['regression_detected']}")
        print(f"     Reason: {regression.get('reason', 'N/A')}")
    
    # Test with empty memory items
    print("   Testing with empty memory items...")
    result = module.process({
        'operation': 'analyze_memory_quality',
        'params': {'memory_items': []}
    })
    
    if result['status'] == 'success':
        analysis = result['result']
        print(f"     Quality Score: {analysis['quality_score']}")
        print(f"     Total Items: {analysis['total_items']}")
    
    # Get comprehensive health status
    print("\n7. Getting comprehensive health status...")
    result = module.process({
        'operation': 'get_health_status'
    })
    
    if result['status'] == 'success':
        health_status = result['result']
        print(f"   Status: {health_status['status']}")
        print(f"   Module: {health_status['module']}")
        print(f"   Version: {health_status['version']}")
        print(f"   Active Alerts: {health_status['active_alerts']}")
        print(f"   Tracked Categories: {health_status['tracked_categories']}")
        print(f"   Total Data Points: {health_status['total_data_points']}")
        
        if health_status['tracked_categories']:
            print("   Categories being monitored:")
            for category in health_status['tracked_categories']:
                print(f"     • {category}")
    else:
        print(f"   Error: {result.get('error', 'Unknown error')}")
    
    # Run comprehensive tests
    print("\n8. Running comprehensive self-tests...")
    test_results = module.test()
    print(f"   Tests Passed: {test_results['passed']}")
    print(f"   Tests Failed: {test_results['failed']}")
    print(f"   Total Tests: {test_results['total']}")
    
    if test_results['results']:
        print("   Test Results:")
        for result in test_results['results']:
            status = "✅ PASS" if "PASS" in result else "❌ FAIL"
            print(f"     {status}: {result}")
    
    # Clean up
    module.close()
    print("\n✅ Example 2 completed successfully!")
    print("\nThis example demonstrated:")
    print("  • Continuous performance monitoring across multiple categories")
    print("  • Memory quality analysis with mixed quality items")
    print("  • Multiple regression detection scenarios")
    print("  • Edge case handling (insufficient data, empty items)")
    print("  • Comprehensive health monitoring")
    print("  • Detailed test result analysis")
    print("  • Real-world simulation of performance degradation")


if __name__ == "__main__":
    main() 