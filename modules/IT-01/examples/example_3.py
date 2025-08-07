#!/usr/bin/env python3
"""
IT-01 Example 3: Real-World Integration Workflow
Phoenix Memory System - Integration Hub Real-World Usage
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module
import time
import json


class WorkflowSimulator:
    """Simulates a real-world workflow using the integration hub"""
    
    def __init__(self, hub):
        self.hub = hub
        self.workflow_id = f"workflow_{int(time.time())}"
        self.step_count = 0
    
    def log_step(self, step_name, details=None):
        """Log a workflow step"""
        self.step_count += 1
        print(f"  Step {self.step_count}: {step_name}")
        if details:
            print(f"     Details: {details}")
    
    def simulate_data_ingestion(self):
        """Simulate data ingestion workflow"""
        self.log_step("Data Ingestion Started")
        
        # DF-01 receives data
        result = self.hub.process({
            'operation': 'send_message',
            'params': {
                'source': 'EXTERNAL',
                'destination': 'DF-01',
                'message_type': 'data_received',
                'payload': {
                    'workflow_id': self.workflow_id,
                    'data_source': 'user_input',
                    'data_size': 1024,
                    'format': 'json'
                }
            }
        })
        
        # DF-01 processes and validates
        result = self.hub.process({
            'operation': 'send_message',
            'params': {
                'source': 'DF-01',
                'destination': 'AI-01',
                'message_type': 'data_validated',
                'payload': {
                    'workflow_id': self.workflow_id,
                    'validation_status': 'success',
                    'data_ready': True
                }
            }
        })
        
        self.log_step("Data Ingestion Completed", "Data validated and ready for processing")
    
    def simulate_ai_analysis(self):
        """Simulate AI analysis workflow"""
        self.log_step("AI Analysis Started")
        
        # AI-01 performs initial analysis
        result = self.hub.process({
            'operation': 'send_message',
            'params': {
                'source': 'AI-01',
                'destination': 'AI-02',
                'message_type': 'initial_analysis_complete',
                'payload': {
                    'workflow_id': self.workflow_id,
                    'patterns_detected': 2,
                    'confidence': 0.75,
                    'requires_deeper_analysis': True
                }
            }
        })
        
        # AI-02 performs deep analysis
        result = self.hub.process({
            'operation': 'send_message',
            'params': {
                'source': 'AI-02',
                'destination': 'AI-03',
                'message_type': 'deep_analysis_complete',
                'payload': {
                    'workflow_id': self.workflow_id,
                    'detailed_patterns': ['pattern_alpha', 'pattern_beta'],
                    'confidence': 0.92,
                    'recommendations': ['action_a', 'action_b']
                }
            }
        })
        
        # AI-03 generates final report
        result = self.hub.process({
            'operation': 'send_message',
            'params': {
                'source': 'AI-03',
                'destination': 'UI-01',
                'message_type': 'analysis_report_ready',
                'payload': {
                    'workflow_id': self.workflow_id,
                    'report_id': f"report_{self.workflow_id}",
                    'summary': 'Analysis completed successfully',
                    'actions_required': 2
                }
            }
        })
        
        self.log_step("AI Analysis Completed", "Deep analysis and report generation complete")
    
    def simulate_user_interaction(self):
        """Simulate user interaction workflow"""
        self.log_step("User Interaction Started")
        
        # UI-01 displays results
        result = self.hub.process({
            'operation': 'send_message',
            'params': {
                'source': 'UI-01',
                'destination': 'UI-02',
                'message_type': 'display_results',
                'payload': {
                    'workflow_id': self.workflow_id,
                    'user_id': 'user_123',
                    'display_data': {
                        'patterns': ['pattern_alpha', 'pattern_beta'],
                        'confidence': 0.92,
                        'recommendations': ['action_a', 'action_b']
                    }
                }
            }
        })
        
        # User provides feedback
        result = self.hub.process({
            'operation': 'send_message',
            'params': {
                'source': 'UI-02',
                'destination': 'AI-01',
                'message_type': 'user_feedback',
                'payload': {
                    'workflow_id': self.workflow_id,
                    'user_id': 'user_123',
                    'feedback': 'positive',
                    'actions_taken': ['action_a'],
                    'comments': 'Analysis was helpful'
                }
            }
        })
        
        # AI-01 learns from feedback
        result = self.hub.process({
            'operation': 'send_message',
            'params': {
                'source': 'AI-01',
                'destination': 'DF-01',
                'message_type': 'learning_update',
                'payload': {
                    'workflow_id': self.workflow_id,
                    'learning_data': {
                        'feedback': 'positive',
                        'patterns_used': ['pattern_alpha', 'pattern_beta'],
                        'accuracy_improvement': 0.05
                    }
                }
            }
        })
        
        self.log_step("User Interaction Completed", "User feedback processed and learning updated")
    
    def simulate_system_optimization(self):
        """Simulate system optimization workflow"""
        self.log_step("System Optimization Started")
        
        # EN-01 analyzes performance
        result = self.hub.process({
            'operation': 'send_message',
            'params': {
                'source': 'EN-01',
                'destination': 'IT-01',
                'message_type': 'performance_analysis',
                'payload': {
                    'workflow_id': self.workflow_id,
                    'performance_metrics': {
                        'processing_time': 2.3,
                        'memory_usage': 512,
                        'cpu_usage': 0.45,
                        'optimization_opportunities': ['cache_improvement', 'parallel_processing']
                    }
                }
            }
        })
        
        # IT-01 applies optimizations
        result = self.hub.process({
            'operation': 'send_message',
            'params': {
                'source': 'IT-01',
                'destination': 'SYSTEM',
                'message_type': 'optimization_applied',
                'payload': {
                    'workflow_id': self.workflow_id,
                    'optimizations': ['cache_improvement', 'parallel_processing'],
                    'expected_improvement': 0.15
                }
            }
        })
        
        self.log_step("System Optimization Completed", "Performance optimizations applied")
    
    def simulate_workflow_completion(self):
        """Simulate workflow completion"""
        self.log_step("Workflow Completion Started")
        
        # Broadcast completion
        result = self.hub.process({
            'operation': 'broadcast_message',
            'params': {
                'source': 'SYSTEM',
                'message_type': 'workflow_complete',
                'payload': {
                    'workflow_id': self.workflow_id,
                    'status': 'success',
                    'total_steps': self.step_count,
                    'modules_involved': ['DF-01', 'AI-01', 'AI-02', 'AI-03', 'UI-01', 'UI-02', 'EN-01', 'IT-01'],
                    'completion_time': time.time(),
                    'summary': 'Complete workflow executed successfully'
                }
            }
        })
        
        self.log_step("Workflow Completed", f"All {self.step_count} steps completed successfully")


def main():
    """Real-world integration workflow example"""
    print("=== IT-01 Integration Hub - Real-World Workflow Example ===")
    
    # Initialize the integration hub
    hub = Module()
    print("✓ Integration Hub initialized")
    
    # Register all modules for the workflow
    workflow_modules = [
        {'id': 'DF-01', 'name': 'Database Foundation', 'type': 'data'},
        {'id': 'AI-01', 'name': 'Pattern Detector', 'type': 'ai'},
        {'id': 'AI-02', 'name': 'Deep Analyzer', 'type': 'ai'},
        {'id': 'AI-03', 'name': 'Report Generator', 'type': 'ai'},
        {'id': 'UI-01', 'name': 'Web Dashboard', 'type': 'ui'},
        {'id': 'UI-02', 'name': 'Mobile Interface', 'type': 'ui'},
        {'id': 'EN-01', 'name': 'Performance Engine', 'type': 'engine'},
        {'id': 'IT-01', 'name': 'Integration Hub', 'type': 'integration'}
    ]
    
    print("\n--- Registering Workflow Modules ---")
    for module in workflow_modules:
        result = hub.process({
            'operation': 'register_module',
            'params': {
                'module_id': module['id'],
                'module_info': {
                    'name': module['name'],
                    'type': module['type'],
                    'version': '1.0.0',
                    'workflow_enabled': True
                }
            }
        })
        if result['status'] == 'success':
            print(f"✓ Registered {module['id']}: {module['name']}")
    
    # Add workflow-specific routing rules
    print("\n--- Adding Workflow Routing Rules ---")
    workflow_rules = [
        {
            'name': 'data_workflow_rule',
            'condition': 'message_type == "data_received"',
            'action': 'route_to_data_processing'
        },
        {
            'name': 'ai_workflow_rule',
            'condition': 'message_type in ["data_validated", "initial_analysis_complete", "deep_analysis_complete"]',
            'action': 'route_to_ai_processing'
        },
        {
            'name': 'ui_workflow_rule',
            'condition': 'message_type in ["analysis_report_ready", "display_results", "user_feedback"]',
            'action': 'route_to_ui_processing'
        },
        {
            'name': 'optimization_rule',
            'condition': 'message_type in ["performance_analysis", "optimization_applied"]',
            'action': 'route_to_optimization'
        }
    ]
    
    for rule in workflow_rules:
        result = hub.process({
            'operation': 'add_routing_rule',
            'params': {'rule': rule}
        })
        if result['status'] == 'success':
            print(f"✓ Added workflow rule: {rule['name']}")
    
    # Create workflow simulator
    simulator = WorkflowSimulator(hub)
    
    print(f"\n--- Executing Real-World Workflow: {simulator.workflow_id} ---")
    
    # Execute workflow phases
    simulator.simulate_data_ingestion()
    time.sleep(0.1)  # Simulate processing time
    
    simulator.simulate_ai_analysis()
    time.sleep(0.1)  # Simulate processing time
    
    simulator.simulate_user_interaction()
    time.sleep(0.1)  # Simulate processing time
    
    simulator.simulate_system_optimization()
    time.sleep(0.1)  # Simulate processing time
    
    simulator.simulate_workflow_completion()
    
    # Wait for all messages to be processed
    time.sleep(0.5)
    
    # Get comprehensive statistics
    print("\n--- Workflow Statistics ---")
    result = hub.process({
        'operation': 'get_hub_stats',
        'params': {}
    })
    
    if result['status'] == 'success':
        stats = result['result']
        bus_stats = stats['message_bus_stats']
        
        print(f"  Workflow ID: {simulator.workflow_id}")
        print(f"  Total steps: {simulator.step_count}")
        print(f"  Registered modules: {stats['registered_modules']}")
        print(f"  Routing rules: {stats['routing_rules']}")
        print(f"  Messages sent: {bus_stats['stats']['messages_sent']}")
        print(f"  Messages delivered: {bus_stats['stats']['messages_delivered']}")
        print(f"  Messages failed: {bus_stats['stats']['messages_failed']}")
        print(f"  Active subscribers: {bus_stats['stats']['active_subscribers']}")
        print(f"  Queue size: {bus_stats['queue_size']}")
        print(f"  History size: {bus_stats['history_size']}")
        
        # Calculate success rate
        total_messages = bus_stats['stats']['messages_sent']
        failed_messages = bus_stats['stats']['messages_failed']
        success_rate = ((total_messages - failed_messages) / total_messages * 100) if total_messages > 0 else 0
        print(f"  Success rate: {success_rate:.1f}%")
    
    # Health check
    print("\n--- System Health Check ---")
    health = hub.health_check()
    print(f"  Status: {health['status']}")
    print(f"  Module: {health['module']}")
    print(f"  Version: {health['version']}")
    
    if 'hub_status' in health:
        hub_status = health['hub_status']
        print(f"  Message bus running: {hub_status['message_bus_running']}")
        print(f"  Registered modules: {hub_status['registered_modules']}")
        print(f"  Queue size: {hub_status['queue_size']}")
    
    # Cleanup
    hub.close()
    print("\n✓ Integration Hub closed")
    print(f"✓ Workflow {simulator.workflow_id} completed successfully")


if __name__ == '__main__':
    main()
