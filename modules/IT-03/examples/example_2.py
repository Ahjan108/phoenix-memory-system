#!/usr/bin/env python3
"""
IT-03 Example 2: Advanced Monitoring Scenarios
Phoenix Memory System - Performance Monitor Advanced Usage
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module
import time
import threading


def simulate_module_operations(monitor, module_id, operation_count=10):
    """Simulate module operations with timing"""
    print(f"  Simulating {operation_count} operations for {module_id}")
    
    for i in range(operation_count):
        # Start operation
        monitor.process({
            'operation': 'start_operation',
            'params': {
                'module_id': module_id,
                'operation_name': f'operation_{i}'
            }
        })
        
        # Simulate work
        time.sleep(0.1 + (hash(f"{module_id}_{i}") % 50) / 1000.0)  # 0.1-0.15 seconds
        
        # End operation (90% success rate)
        success = (hash(f"{module_id}_{i}") % 10) < 9
        monitor.process({
            'operation': 'end_operation',
            'params': {
                'module_id': module_id,
                'operation_name': f'operation_{i}',
                'success': success
            }
        })
        
        # Record memory usage
        memory_bytes = 1024 * 1024 * (1 + (hash(f"{module_id}_{i}") % 5))  # 1-5MB
        monitor.process({
            'operation': 'record_memory_usage',
            'params': {
                'module_id': module_id,
                'memory_bytes': memory_bytes
            }
        })
    
    print(f"  ✓ Completed {operation_count} operations for {module_id}")


def main():
    """Advanced performance monitoring example"""
    print("=== IT-03 Performance Monitor - Advanced Example ===")
    
    # Initialize the performance monitor
    monitor = Module()
    print("✓ Performance Monitor initialized")
    
    # Start monitoring multiple modules
    print("\n--- Starting Module Monitoring ---")
    modules_to_monitor = ['DF-01', 'AI-01', 'UI-01', 'EN-01', 'IT-01', 'IT-02']
    
    for module_id in modules_to_monitor:
        result = monitor.process({
            'operation': 'start_monitoring',
            'params': {'module_id': module_id}
        })
        
        if result['status'] == 'success':
            print(f"✓ Started monitoring {module_id}")
    
    # Simulate concurrent operations
    print("\n--- Simulating Concurrent Operations ---")
    
    # Create threads for concurrent simulation
    threads = []
    for module_id in modules_to_monitor:
        thread = threading.Thread(
            target=simulate_module_operations,
            args=(monitor, module_id, 5)
        )
        threads.append(thread)
        thread.start()
    
    # Wait for all threads to complete
    for thread in threads:
        thread.join()
    
    print("✓ All concurrent operations completed")
    
    # Record accuracy metrics for AI modules
    print("\n--- Recording AI Accuracy Metrics ---")
    ai_modules = ['AI-01', 'AI-02', 'AI-03']
    test_types = ['classification', 'regression', 'clustering']
    
    for module_id in ai_modules:
        for test_type in test_types:
            accuracy = 85.0 + (hash(f"{module_id}_{test_type}") % 15)  # 85-99%
            result = monitor.process({
                'operation': 'record_accuracy',
                'params': {
                    'module_id': module_id,
                    'accuracy_percent': accuracy,
                    'context': {
                        'test_type': test_type,
                        'dataset': 'validation_set',
                        'model_version': '1.0.0'
                    }
                }
            })
            
            if result['status'] == 'success':
                print(f"✓ Recorded {test_type} accuracy for {module_id}: {accuracy:.1f}%")
    
    # Get comprehensive statistics
    print("\n--- Comprehensive Performance Statistics ---")
    
    for module_id in modules_to_monitor:
        result = monitor.process({
            'operation': 'get_module_stats',
            'params': {
                'module_id': module_id,
                'time_range_minutes': 60
            }
        })
        
        if result['status'] == 'success':
            stats = result['result']
            print(f"\n  {module_id} Performance:")
            
            if 'response_time' in stats and stats['response_time']:
                rt_stats = stats['response_time']
                print(f"    Response Time: {rt_stats['avg']:.3f}s avg ({rt_stats['min']:.3f}s - {rt_stats['max']:.3f}s)")
            
            if 'throughput' in stats and stats['throughput']:
                tp_stats = stats['throughput']
                print(f"    Throughput: {tp_stats['avg']:.2f} ops/sec avg")
            
            if 'success_rate' in stats and stats['success_rate']:
                sr_stats = stats['success_rate']
                print(f"    Success Rate: {sr_stats['avg']:.1f}% avg")
            
            if 'memory_usage' in stats and stats['memory_usage']:
                mem_stats = stats['memory_usage']
                print(f"    Memory Usage: {mem_stats['avg']:.2f} MB avg")
    
    # Analyze system performance
    print("\n--- System Performance Analysis ---")
    
    # Get system status
    result = monitor.process({
        'operation': 'get_system_status',
        'params': {}
    })
    
    if result['status'] == 'success':
        status = result['result']
        print(f"  System Resources:")
        print(f"    CPU Usage: {status.get('cpu_usage', 'N/A')}%")
        print(f"    Memory Usage: {status.get('memory_usage', 'N/A')}%")
        print(f"    Disk Usage: {status.get('disk_usage', 'N/A')}%")
        print(f"    Available Memory: {status.get('memory_available', 'N/A')} bytes")
        print(f"    Free Disk Space: {status.get('disk_free', 'N/A')} bytes")
        print(f"    Active Monitors: {status.get('active_monitors', 'N/A')}")
        print(f"    Total Metrics: {status.get('total_metrics', 'N/A')}")
        print(f"    Active Alerts: {status.get('active_alerts', 'N/A')}")
    
    # Check for performance alerts
    print("\n--- Performance Alerts Analysis ---")
    
    # Get all alerts
    result = monitor.process({
        'operation': 'get_alerts',
        'params': {
            'time_range_minutes': 60
        }
    })
    
    if result['status'] == 'success':
        alerts = result['result']
        print(f"  Found {len(alerts)} alerts in the last hour")
        
        # Group alerts by severity
        severity_counts = {}
        for alert in alerts:
            severity = alert.get('severity', 'unknown')
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        for severity, count in severity_counts.items():
            print(f"    {severity.title()}: {count} alerts")
        
        # Show recent alerts
        if alerts:
            print(f"\n  Recent Alerts:")
            for alert in alerts[:5]:  # Show first 5 alerts
                print(f"    {alert['timestamp']}: {alert['module_id']}.{alert['metric_type']} = {alert['value']} (threshold: {alert['threshold']})")
    
    # Performance comparison
    print("\n--- Module Performance Comparison ---")
    
    comparison_data = {}
    for module_id in modules_to_monitor:
        result = monitor.process({
            'operation': 'get_statistics',
            'params': {
                'module_id': module_id,
                'metric_type': 'response_time',
                'time_range_minutes': 60
            }
        })
        
        if result['status'] == 'success' and result['result']:
            stats = result['result']
            comparison_data[module_id] = {
                'avg_response_time': stats.get('avg', 0),
                'max_response_time': stats.get('max', 0),
                'operation_count': stats.get('count', 0)
            }
    
    # Sort by average response time
    sorted_modules = sorted(comparison_data.items(), key=lambda x: x[1]['avg_response_time'])
    
    print(f"  Performance Ranking (by avg response time):")
    for i, (module_id, data) in enumerate(sorted_modules, 1):
        print(f"    {i}. {module_id}: {data['avg_response_time']:.3f}s avg ({data['operation_count']} operations)")
    
    # Stop monitoring
    print("\n--- Stopping Module Monitoring ---")
    for module_id in modules_to_monitor:
        result = monitor.process({
            'operation': 'stop_monitoring',
            'params': {'module_id': module_id}
        })
        
        if result['status'] == 'success':
            print(f"✓ Stopped monitoring {module_id}")
    
    # Final health check
    print("\n--- Final Health Check ---")
    health = monitor.health_check()
    print(f"  Status: {health['status']}")
    print(f"  Module: {health['module']}")
    print(f"  Version: {health['version']}")
    
    if 'monitor_status' in health:
        monitor_status = health['monitor_status']
        print(f"  Monitoring Enabled: {monitor_status.get('monitoring_enabled', 'N/A')}")
        print(f"  Active Monitors: {monitor_status.get('active_monitors', 'N/A')}")
        print(f"  Metrics History: {monitor_status.get('metrics_history_size', 'N/A')}")
        print(f"  Recent Alerts: {monitor_status.get('recent_alerts', 'N/A')}")
    
    # Cleanup
    monitor.close()
    print("\n✓ Performance Monitor closed")


if __name__ == '__main__':
    main()
