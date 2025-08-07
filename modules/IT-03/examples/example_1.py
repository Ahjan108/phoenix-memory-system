#!/usr/bin/env python3
"""
IT-03 Example 1: Basic Performance Monitoring
Phoenix Memory System - Performance Monitor Basic Usage
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module
import time


def main():
    """Basic performance monitoring example"""
    print("=== IT-03 Performance Monitor - Basic Example ===")
    
    # Initialize the performance monitor
    monitor = Module()
    print("✓ Performance Monitor initialized")
    
    # Record basic metrics
    print("\n--- Recording Basic Metrics ---")
    
    # Record response time for different modules
    modules = ['DF-01', 'AI-01', 'UI-01', 'EN-01']
    for module_id in modules:
        result = monitor.process({
            'operation': 'record_metric',
            'params': {
                'module_id': module_id,
                'metric_type': 'response_time',
                'value': 1.0 + (hash(module_id) % 100) / 100.0,  # Simulate different response times
                'unit': 'seconds'
            }
        })
        
        if result['status'] == 'success':
            print(f"✓ Recorded response time for {module_id}")
    
    # Record memory usage
    print("\n--- Recording Memory Usage ---")
    for module_id in modules:
        result = monitor.process({
            'operation': 'record_memory_usage',
            'params': {
                'module_id': module_id,
                'memory_bytes': 1024 * 1024 * (1 + hash(module_id) % 10)  # 1-10MB
            }
        })
        
        if result['status'] == 'success':
            print(f"✓ Recorded memory usage for {module_id}")
    
    # Record accuracy for AI modules
    print("\n--- Recording Accuracy Metrics ---")
    ai_modules = ['AI-01', 'AI-02', 'AI-03']
    for module_id in ai_modules:
        result = monitor.process({
            'operation': 'record_accuracy',
            'params': {
                'module_id': module_id,
                'accuracy_percent': 85.0 + (hash(module_id) % 15),  # 85-99%
                'context': {
                    'test_type': 'classification',
                    'dataset': 'validation_set'
                }
            }
        })
        
        if result['status'] == 'success':
            print(f"✓ Recorded accuracy for {module_id}")
    
    # Get system status
    print("\n--- System Status ---")
    result = monitor.process({
        'operation': 'get_system_status',
        'params': {}
    })
    
    if result['status'] == 'success':
        status = result['result']
        print(f"  CPU Usage: {status.get('cpu_usage', 'N/A')}%")
        print(f"  Memory Usage: {status.get('memory_usage', 'N/A')}%")
        print(f"  Disk Usage: {status.get('disk_usage', 'N/A')}%")
        print(f"  Active Monitors: {status.get('active_monitors', 'N/A')}")
        print(f"  Total Metrics: {status.get('total_metrics', 'N/A')}")
        print(f"  Active Alerts: {status.get('active_alerts', 'N/A')}")
    
    # Get metrics for a specific module
    print("\n--- Module Metrics ---")
    result = monitor.process({
        'operation': 'get_metrics',
        'params': {
            'module_id': 'DF-01',
            'time_range_minutes': 60
        }
    })
    
    if result['status'] == 'success':
        metrics = result['result']
        print(f"  Retrieved {result['count']} metrics for DF-01")
        
        for metric in metrics[:3]:  # Show first 3 metrics
            print(f"    {metric['metric_type']}: {metric['value']} {metric['unit']}")
    
    # Get statistics for a module
    print("\n--- Module Statistics ---")
    result = monitor.process({
        'operation': 'get_module_stats',
        'params': {
            'module_id': 'AI-01',
            'time_range_minutes': 60
        }
    })
    
    if result['status'] == 'success':
        stats = result['result']
        print(f"  Statistics for AI-01:")
        
        for metric_type, metric_stats in stats.items():
            if metric_stats:
                print(f"    {metric_type}:")
                print(f"      Count: {metric_stats.get('count', 'N/A')}")
                print(f"      Average: {metric_stats.get('avg', 'N/A'):.2f}")
                print(f"      Min: {metric_stats.get('min', 'N/A'):.2f}")
                print(f"      Max: {metric_stats.get('max', 'N/A'):.2f}")
    
    # Check for alerts
    print("\n--- Performance Alerts ---")
    result = monitor.process({
        'operation': 'get_alerts',
        'params': {
            'time_range_minutes': 60
        }
    })
    
    if result['status'] == 'success':
        alerts = result['result']
        print(f"  Found {result['count']} alerts in the last hour")
        
        for alert in alerts[:3]:  # Show first 3 alerts
            print(f"    {alert['module_id']}.{alert['metric_type']}: {alert['value']} (threshold: {alert['threshold']})")
    
    # Health check
    print("\n--- Health Check ---")
    health = monitor.health_check()
    print(f"  Status: {health['status']}")
    print(f"  Module: {health['module']}")
    print(f"  Version: {health['version']}")
    
    if 'monitor_status' in health:
        monitor_status = health['monitor_status']
        print(f"  Monitoring Enabled: {monitor_status.get('monitoring_enabled', 'N/A')}")
        print(f"  Active Monitors: {monitor_status.get('active_monitors', 'N/A')}")
        print(f"  Metrics History: {monitor_status.get('metrics_history_size', 'N/A')}")
    
    # Cleanup
    monitor.close()
    print("\n✓ Performance Monitor closed")


if __name__ == '__main__':
    main()
