#!/usr/bin/env python3
"""
Example 3: Real-world Integration and Error Handling
AI-09 Regression Guard Module - Phoenix Memory System

This example demonstrates real-world usage:
- Integration with external data sources
- Error handling and recovery
- Configuration management
- Performance optimization
"""

import sys
import os
import json
import time
import random
from datetime import datetime, timedelta
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module
from ai_09 import generate_test_metrics, generate_test_memory_items


def create_config_file():
    """Create a configuration file for testing"""
    config = {
        "quality_threshold": 0.85,
        "regression_threshold": 0.08,
        "min_data_points": 15,
        "alert_settings": {
            "enable_alerts": True,
            "alert_cooldown_hours": 6,
            "severity_levels": {
                "critical": 0.3,
                "high": 0.2,
                "medium": 0.1,
                "low": 0.05
            }
        },
        "performance_categories": [
            "api_response",
            "database_queries",
            "memory_usage",
            "error_rates"
        ]
    }
    
    config_path = "/tmp/ai_09_config.json"
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    return config_path


def simulate_external_data_source():
    """Simulate data from external sources with potential issues"""
    data_sources = [
        {
            "name": "production_api",
            "metrics": {
                "response_time": 0.12 + random.random() * 0.08,
                "success_rate": 0.98 - random.random() * 0.03,
                "throughput": 950 + random.random() * 100,
                "error_count": random.randint(0, 5)
            },
            "reliability": 0.95
        },
        {
            "name": "staging_api",
            "metrics": {
                "response_time": 0.15 + random.random() * 0.1,
                "success_rate": 0.95 - random.random() * 0.05,
                "throughput": 800 + random.random() * 150,
                "error_count": random.randint(0, 8)
            },
            "reliability": 0.88
        },
        {
            "name": "legacy_system",
            "metrics": {
                "response_time": 0.25 + random.random() * 0.15,
                "success_rate": 0.92 - random.random() * 0.08,
                "throughput": 600 + random.random() * 200,
                "error_count": random.randint(0, 12)
            },
            "reliability": 0.75
        }
    ]
    
    return data_sources


def create_realistic_memory_dataset():
    """Create a realistic memory dataset with various quality levels"""
    memory_items = []
    
    # High-quality verified facts
    verified_facts = [
        {
            "content": "The Phoenix Memory System is designed to provide intelligent memory management with quality regression detection capabilities.",
            "type": "fact",
            "confidence": 0.95,
            "source": "system_documentation",
            "tags": "verified,official,documentation"
        },
        {
            "content": "Quality regression detection requires sufficient historical data to establish baseline performance metrics.",
            "type": "fact",
            "confidence": 0.92,
            "source": "technical_specification",
            "tags": "verified,technical,regression"
        }
    ]
    
    # User-generated insights
    user_insights = [
        {
            "content": "The regression guard seems to work well for detecting sudden drops in performance.",
            "type": "insight",
            "confidence": 0.78,
            "source": "user_feedback",
            "tags": "insight,user,performance"
        },
        {
            "content": "We should monitor both API response times and database query performance.",
            "type": "insight",
            "confidence": 0.82,
            "source": "developer_observation",
            "tags": "insight,monitoring,api"
        }
    ]
    
    # Rules and guidelines
    rules = [
        {
            "content": "Always check historical data before making regression decisions.",
            "type": "rule",
            "confidence": 0.88,
            "source": "best_practices",
            "tags": "rule,historical,decision"
        },
        {
            "content": "Quality thresholds should be adjusted based on system requirements.",
            "type": "rule",
            "confidence": 0.85,
            "source": "configuration_guide",
            "tags": "rule,threshold,configuration"
        }
    ]
    
    # Problematic items (for testing error handling)
    problematic_items = [
        {
            "content": "",  # Empty content
            "type": "fact",
            "confidence": 0.9,
            "source": "corrupted_data",
            "tags": "error,empty"
        },
        {
            "content": "This item has very low confidence and should be flagged",
            "type": "insight",
            "confidence": 0.2,  # Very low confidence
            "source": "unreliable_source",
            "tags": "low_confidence,unreliable"
        },
        {
            "content": "Invalid memory type for testing error handling",
            "type": "invalid_type",  # Invalid type
            "confidence": 0.7,
            "source": "test_data",
            "tags": "invalid,test"
        }
    ]
    
    memory_items.extend(verified_facts)
    memory_items.extend(user_insights)
    memory_items.extend(rules)
    memory_items.extend(problematic_items)
    
    # Add IDs and timestamps
    for i, item in enumerate(memory_items):
        item["id"] = i + 1
        item["created_at"] = (datetime.now() - timedelta(days=random.randint(0, 30))).isoformat()
    
    return memory_items


def test_error_handling_scenarios(module):
    """Test various error handling scenarios"""
    print("\n🔧 Testing Error Handling Scenarios...")
    
    # Test 1: Invalid operation
    print("   Test 1: Invalid operation")
    result = module.process({
        'operation': 'invalid_operation',
        'params': {}
    })
    print(f"     Status: {result['status']}")
    print(f"     Error: {result.get('error', 'None')}")
    
    # Test 2: Missing required parameters
    print("   Test 2: Missing required parameters")
    result = module.process({
        'operation': 'analyze_memory_quality',
        'params': {}  # Missing memory_items
    })
    print(f"     Status: {result['status']}")
    
    # Test 3: Invalid data types
    print("   Test 3: Invalid data types")
    result = module.process({
        'operation': 'analyze_memory_quality',
        'params': {'memory_items': "not_a_list"}
    })
    print(f"     Status: {result['status']}")
    
    # Test 4: Corrupted data
    print("   Test 4: Corrupted data")
    corrupted_items = [
        {"id": 1, "content": None, "type": "fact", "confidence": 0.9},
        {"id": 2, "content": "Valid item", "type": "fact", "confidence": "not_a_number"}
    ]
    result = module.process({
        'operation': 'analyze_memory_quality',
        'params': {'memory_items': corrupted_items}
    })
    print(f"     Status: {result['status']}")
    
    # Test 5: Extremely large dataset
    print("   Test 5: Large dataset handling")
    large_items = generate_test_memory_items(1000)
    start_time = time.time()
    result = module.process({
        'operation': 'analyze_memory_quality',
        'params': {'memory_items': large_items}
    })
    processing_time = time.time() - start_time
    print(f"     Status: {result['status']}")
    print(f"     Processing Time: {processing_time:.3f}s")
    if result['status'] == 'success':
        print(f"     Items Processed: {result['result']['total_items']}")


def test_integration_scenarios(module):
    """Test integration scenarios with external data"""
    print("\n🔗 Testing Integration Scenarios...")
    
    # Test 1: Multiple data sources
    print("   Test 1: Multiple data sources")
    data_sources = simulate_external_data_source()
    
    for source in data_sources:
        print(f"     Processing {source['name']}...")
        
        # Convert external metrics to standard format
        metrics = source['metrics']
        result = module.process({
            'operation': 'track_performance_metrics',
            'params': {
                'metrics': metrics,
                'category': source['name']
            }
        })
        
        if result['status'] == 'success':
            print(f"       ✅ Metrics tracked successfully")
        else:
            print(f"       ❌ Error: {result.get('error', 'Unknown error')}")
    
    # Test 2: Realistic memory analysis
    print("   Test 2: Realistic memory analysis")
    realistic_items = create_realistic_memory_dataset()
    
    result = module.process({
        'operation': 'analyze_memory_quality',
        'params': {'memory_items': realistic_items}
    })
    
    if result['status'] == 'success':
        analysis = result['result']
        print(f"     Quality Score: {analysis['quality_score']:.3f}")
        print(f"     Total Items: {analysis['total_items']}")
        print(f"     Issues Found: {len(analysis['issues'])}")
        print(f"     Regression Detected: {analysis['regression_detected']}")
        
        # Show quality distribution
        distribution = analysis['quality_distribution']
        print(f"     Quality Distribution:")
        for level, count in distribution.items():
            print(f"       {level.capitalize()}: {count}")
    else:
        print(f"     Error: {result.get('error', 'Unknown error')}")
    
    # Test 3: Performance regression detection
    print("   Test 3: Performance regression detection")
    
    # Simulate historical performance data
    historical_data = []
    for i in range(30):
        historical_data.append({
            "accuracy": 0.95 - random.random() * 0.05,
            "response_time": 0.08 + random.random() * 0.04,
            "throughput": 1100 + random.random() * 200,
            "error_rate": 0.01 + random.random() * 0.02
        })
    
    # Simulate current degraded performance
    current_metrics = {
        "accuracy": 0.75,  # Significant drop
        "response_time": 0.18,  # Much slower
        "throughput": 700,  # Reduced capacity
        "error_rate": 0.06  # Higher error rate
    }
    
    result = module.process({
        'operation': 'detect_quality_regression',
        'params': {
            'current_metrics': current_metrics,
            'historical_metrics': historical_data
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
                severity = "CRITICAL" if abs(z_score) > 3 else "HIGH" if abs(z_score) > 2 else "MEDIUM" if abs(z_score) > 1 else "LOW"
                print(f"       {metric}: {z_score:.3f} ({severity})")
    else:
        print(f"     Error: {result.get('error', 'Unknown error')}")


def main():
    """Main example function"""
    print("🚀 AI-09 Regression Guard - Example 3: Real-world Integration")
    print("=" * 70)
    
    # Create configuration file
    print("\n1. Creating configuration file...")
    config_path = create_config_file()
    print(f"   Configuration file created: {config_path}")
    
    # Initialize module with configuration
    print("\n2. Initializing module with configuration...")
    try:
        module = Module(config_path)
        print("   ✅ Module initialized successfully with configuration")
    except Exception as e:
        print(f"   ❌ Module initialization failed: {e}")
        return
    
    # Check health with configuration
    print("\n3. Health check with configuration...")
    health = module.health_check()
    print(f"   Status: {health['status']}")
    print(f"   Module: {health['module']} v{health['version']}")
    
    # Test error handling scenarios
    test_error_handling_scenarios(module)
    
    # Test integration scenarios
    test_integration_scenarios(module)
    
    # Test configuration-based operations
    print("\n⚙️  Testing Configuration-Based Operations...")
    
    # Test with different quality thresholds
    print("   Testing with different quality thresholds...")
    test_items = create_realistic_memory_dataset()
    
    result = module.process({
        'operation': 'analyze_memory_quality',
        'params': {'memory_items': test_items}
    })
    
    if result['status'] == 'success':
        analysis = result['result']
        print(f"     Quality Score: {analysis['quality_score']:.3f}")
        print(f"     Quality Threshold: 0.85 (from config)")
        print(f"     Regression Detected: {analysis['regression_detected']}")
        
        if analysis['regression_detected']:
            print("     ⚠️  Quality regression detected based on configured threshold")
        else:
            print("     ✅ Quality is above configured threshold")
    
    # Performance monitoring with multiple categories
    print("\n📊 Performance Monitoring with Multiple Categories...")
    
    categories = ["api_performance", "database_performance", "user_experience", "system_health"]
    
    for category in categories:
        print(f"   Monitoring category: {category}")
        
        # Simulate performance metrics for this category
        metrics = {
            "response_time": 0.1 + random.random() * 0.1,
            "success_rate": 0.95 - random.random() * 0.1,
            "throughput": 1000 + random.random() * 500,
            "error_rate": 0.02 + random.random() * 0.03
        }
        
        result = module.process({
            'operation': 'track_performance_metrics',
            'params': {
                'metrics': metrics,
                'category': category
            }
        })
        
        if result['status'] == 'success':
            print(f"     ✅ Metrics tracked successfully")
        else:
            print(f"     ❌ Error: {result.get('error', 'Unknown error')}")
    
    # Get comprehensive health status
    print("\n📈 Getting Comprehensive Health Status...")
    result = module.process({
        'operation': 'get_health_status'
    })
    
    if result['status'] == 'success':
        health_status = result['result']
        print(f"   Status: {health_status['status']}")
        print(f"   Module: {health_status['module']}")
        print(f"   Version: {health_status['version']}")
        print(f"   Active Alerts: {health_status['active_alerts']}")
        print(f"   Tracked Categories: {len(health_status['tracked_categories'])}")
        print(f"   Total Data Points: {health_status['total_data_points']}")
        
        if health_status['tracked_categories']:
            print("   Categories being monitored:")
            for category in health_status['tracked_categories']:
                print(f"     • {category}")
    else:
        print(f"   Error: {result.get('error', 'Unknown error')}")
    
    # Run comprehensive tests
    print("\n🧪 Running Comprehensive Tests...")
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
    
    # Remove temporary config file
    try:
        os.remove(config_path)
        print(f"\n🗑️  Cleaned up temporary config file: {config_path}")
    except:
        pass
    
    print("\n✅ Example 3 completed successfully!")
    print("\nThis example demonstrated:")
    print("  • Configuration file management")
    print("  • Integration with external data sources")
    print("  • Comprehensive error handling scenarios")
    print("  • Real-world data processing")
    print("  • Performance monitoring across multiple categories")
    print("  • Quality threshold management")
    print("  • Resource cleanup and maintenance")


if __name__ == "__main__":
    main() 