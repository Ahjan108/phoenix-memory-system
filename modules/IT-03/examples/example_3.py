#!/usr/bin/env python3
"""
IT-03 Example 3: Real-World Monitoring Workflows
Phoenix Memory System - Performance Monitor Real-World Usage
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module
import time
import threading
import random


class PerformanceWorkflowSimulator:
    """Simulates real-world performance monitoring workflows"""
    
    def __init__(self, monitor):
        self.monitor = monitor
        self.workflow_id = f"workflow_{int(time.time())}"
        self.step_count = 0
    
    def log_step(self, step_name, details=None):
        """Log a workflow step"""
        self.step_count += 1
        print(f"  Step {self.step_count}: {step_name}")
        if details:
            print(f"     Details: {details}")
    
    def simulate_data_processing_workflow(self):
        """Simulate data processing performance monitoring"""
        self.log_step("Data Processing Workflow Started")
        
        # Monitor DF-01 database operations
        self.monitor.process({
            'operation': 'start_monitoring',
            'params': {'module_id': 'DF-01'}
        })
        
        # Simulate database operations
        operations = ['create', 'read', 'update', 'delete', 'query']
        for operation in operations:
            self.monitor.process({
                'operation': 'start_operation',
                'params': {
                    'module_id': 'DF-01',
                    'operation_name': f'db_{operation}'
                }
            })
            
            # Simulate operation duration
            time.sleep(0.05 + random.random() * 0.1)
            
            # Record memory usage
            memory_bytes = 1024 * 1024 * (1 + random.randint(0, 5))
            self.monitor.process({
                'operation': 'record_memory_usage',
                'params': {
                    'module_id': 'DF-01',
                    'memory_bytes': memory_bytes
                }
            })
            
            # End operation
            success = random.random() > 0.1  # 90% success rate
            self.monitor.process({
                'operation': 'end_operation',
                'params': {
                    'module_id': 'DF-01',
                    'operation_name': f'db_{operation}',
                    'success': success
                }
            })
        
        self.log_step("Data Processing Workflow Completed", "Database operations monitored")
    
    def simulate_ai_analysis_workflow(self):
        """Simulate AI analysis performance monitoring"""
        self.log_step("AI Analysis Workflow Started")
        
        # Monitor AI modules
        ai_modules = ['AI-01', 'AI-02', 'AI-03']
        for module_id in ai_modules:
            self.monitor.process({
                'operation': 'start_monitoring',
                'params': {'module_id': module_id}
            })
        
        # Simulate AI operations
        ai_operations = ['pattern_detection', 'classification', 'regression', 'clustering']
        for operation in ai_operations:
            for module_id in ai_modules:
                self.monitor.process({
                    'operation': 'start_operation',
                    'params': {
                        'module_id': module_id,
                        'operation_name': operation
                    }
                })
                
                # Simulate AI processing time
                time.sleep(0.1 + random.random() * 0.2)
                
                # Record accuracy
                accuracy = 85.0 + random.random() * 15.0
                self.monitor.process({
                    'operation': 'record_accuracy',
                    'params': {
                        'module_id': module_id,
                        'accuracy_percent': accuracy,
                        'context': {
                            'operation': operation,
                            'dataset_size': random.randint(1000, 10000),
                            'model_version': '1.0.0'
                        }
                    }
                })
                
                # Record memory usage
                memory_bytes = 1024 * 1024 * (2 + random.randint(0, 8))
                self.monitor.process({
                    'operation': 'record_memory_usage',
                    'params': {
                        'module_id': module_id,
                        'memory_bytes': memory_bytes
                    }
                })
                
                # End operation
                success = random.random() > 0.05  # 95% success rate
                self.monitor.process({
                    'operation': 'end_operation',
                    'params': {
                        'module_id': module_id,
                        'operation_name': operation,
                        'success': success
                    }
                })
        
        self.log_step("AI Analysis Workflow Completed", "AI operations monitored")
    
    def simulate_user_interface_workflow(self):
        """Simulate UI performance monitoring"""
        self.log_step("User Interface Workflow Started")
        
        # Monitor UI modules
        ui_modules = ['UI-01', 'UI-02']
        for module_id in ui_modules:
            self.monitor.process({
                'operation': 'start_monitoring',
                'params': {'module_id': module_id}
            })
        
        # Simulate UI operations
        ui_operations = ['render_page', 'handle_click', 'load_data', 'update_view']
        for operation in ui_operations:
            for module_id in ui_modules:
                self.monitor.process({
                    'operation': 'start_operation',
                    'params': {
                        'module_id': module_id,
                        'operation_name': operation
                    }
                })
                
                # Simulate UI response time
                time.sleep(0.01 + random.random() * 0.05)
                
                # Record memory usage
                memory_bytes = 1024 * 1024 * (1 + random.randint(0, 3))
                self.monitor.process({
                    'operation': 'record_memory_usage',
                    'params': {
                        'module_id': module_id,
                        'memory_bytes': memory_bytes
                    }
                })
                
                # End operation
                success = random.random() > 0.02  # 98% success rate
                self.monitor.process({
                    'operation': 'end_operation',
                    'params': {
                        'module_id': module_id,
                        'operation_name': operation,
                        'success': success
                    }
                })
        
        self.log_step("User Interface Workflow Completed", "UI operations monitored")
    
    def simulate_integration_workflow(self):
        """Simulate integration performance monitoring"""
        self.log_step("Integration Workflow Started")
        
        # Monitor integration modules
        integration_modules = ['IT-01', 'IT-02']
        for module_id in integration_modules:
            self.monitor.process({
                'operation': 'start_monitoring',
                'params': {'module_id': module_id}
            })
        
        # Simulate integration operations
        integration_operations = ['send_message', 'receive_message', 'process_data', 'route_request']
        for operation in integration_operations:
            for module_id in integration_modules:
                self.monitor.process({
                    'operation': 'start_operation',
                    'params': {
                        'module_id': module_id,
                        'operation_name': operation
                    }
                })
                
                # Simulate integration processing
                time.sleep(0.02 + random.random() * 0.08)
                
                # Record memory usage
                memory_bytes = 1024 * 1024 * (1 + random.randint(0, 4))
                self.monitor.process({
                    'operation': 'record_memory_usage',
                    'params': {
                        'module_id': module_id,
                        'memory_bytes': memory_bytes
                    }
                })
                
                # End operation
                success = random.random() > 0.03  # 97% success rate
                self.monitor.process({
                    'operation': 'end_operation',
                    'params': {
                        'module_id': module_id,
                        'operation_name': operation,
                        'success': success
                    }
                })
        
        self.log_step("Integration Workflow Completed", "Integration operations monitored")
    
    def generate_performance_report(self):
        """Generate comprehensive performance report"""
        self.log_step("Generating Performance Report")
        
        # Get system status
        result = self.monitor.process({
            'operation': 'get_system_status',
            'params': {}
        })
        
        if result['status'] == 'success':
            status = result['result']
            print(f"\n  System Performance Summary:")
            print(f"    CPU Usage: {status.get('cpu_usage', 'N/A')}%")
            print(f"    Memory Usage: {status.get('memory_usage', 'N/A')}%")
            print(f"    Active Monitors: {status.get('active_monitors', 'N/A')}")
            print(f"    Total Metrics: {status.get('total_metrics', 'N/A')}")
        
        # Get module statistics
        modules = ['DF-01', 'AI-01', 'AI-02', 'AI-03', 'UI-01', 'UI-02', 'IT-01', 'IT-02']
        
        print(f"\n  Module Performance Summary:")
        for module_id in modules:
            result = self.monitor.process({
                'operation': 'get_module_stats',
                'params': {
                    'module_id': module_id,
                    'time_range_minutes': 60
                }
            })
            
            if result['status'] == 'success' and result['result']:
                stats = result['result']
                print(f"\n    {module_id}:")
                
                if 'response_time' in stats and stats['response_time']:
                    rt = stats['response_time']
                    print(f"      Response Time: {rt['avg']:.3f}s avg")
                
                if 'success_rate' in stats and stats['success_rate']:
                    sr = stats['success_rate']
                    print(f"      Success Rate: {sr['avg']:.1f}% avg")
                
                if 'memory_usage' in stats and stats['memory_usage']:
                    mem = stats['memory_usage']
                    print(f"      Memory Usage: {mem['avg']:.2f} MB avg")
                
                if 'accuracy' in stats and stats['accuracy']:
                    acc = stats['accuracy']
                    print(f"      Accuracy: {acc['avg']:.1f}% avg")
        
        # Get alerts
        result = self.monitor.process({
            'operation': 'get_alerts',
            'params': {
                'time_range_minutes': 60
            }
        })
        
        if result['status'] == 'success':
            alerts = result['result']
            print(f"\n  Performance Alerts: {len(alerts)} total")
            
            if alerts:
                print(f"    Recent Alerts:")
                for alert in alerts[:3]:
                    print(f"      {alert['module_id']}.{alert['metric_type']}: {alert['value']} (threshold: {alert['threshold']})")
        
        self.log_step("Performance Report Generated", f"Workflow {self.workflow_id} completed")


def main():
    """Real-world performance monitoring workflow example"""
    print("=== IT-03 Performance Monitor - Real-World Workflow Example ===")
    
    # Initialize the performance monitor
    monitor = Module()
    print("✓ Performance Monitor initialized")
    
    # Create workflow simulator
    simulator = PerformanceWorkflowSimulator(monitor)
    
    print(f"\n--- Executing Real-World Performance Monitoring: {simulator.workflow_id} ---")
    
    # Execute different workflow phases
    simulator.simulate_data_processing_workflow()
    time.sleep(0.5)  # Brief pause between workflows
    
    simulator.simulate_ai_analysis_workflow()
    time.sleep(0.5)  # Brief pause between workflows
    
    simulator.simulate_user_interface_workflow()
    time.sleep(0.5)  # Brief pause between workflows
    
    simulator.simulate_integration_workflow()
    time.sleep(0.5)  # Brief pause between workflows
    
    # Generate comprehensive performance report
    simulator.generate_performance_report()
    
    # Stop monitoring all modules
    print("\n--- Stopping All Monitoring ---")
    all_modules = ['DF-01', 'AI-01', 'AI-02', 'AI-03', 'UI-01', 'UI-02', 'IT-01', 'IT-02']
    
    for module_id in all_modules:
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
    print(f"✓ Workflow {simulator.workflow_id} completed successfully")


if __name__ == '__main__':
    main()
