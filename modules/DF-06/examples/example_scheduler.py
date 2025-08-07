#!/usr/bin/env python3
"""
Example: Backup Scheduler
Shows how to use automated backup scheduling
"""

import sys
import os
import time
import json
import tempfile
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module

def main():
    """Demonstrate backup scheduler functionality"""
    print("=" * 60)
    print("DF-06 Backup System - Scheduler Example")
    print("=" * 60)
    
    # Create temporary config for scheduler demo
    temp_dir = tempfile.mkdtemp()
    config_path = os.path.join(temp_dir, 'scheduler_config.json')
    
    # Configure for frequent backups (for demo purposes)
    config = {
        "db_path": "phoenix_memory.db",
        "backup_dir": os.path.join(temp_dir, "scheduled_backups"),
        "schedule_enabled": False,  # We'll enable manually
        "backup_interval": 5,  # 5 seconds for demo
        "max_backups": 3,
        "compression": False  # Faster for demo
    }
    
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"Created demo config at: {config_path}")
    print(f"Backup directory: {config['backup_dir']}")
    print(f"Backup interval: {config['backup_interval']} seconds")
    
    # Initialize module with scheduler config
    backup_module = Module(config_path)
    
    # Check initial state
    health = backup_module.health_check()
    print(f"\nInitial state:")
    print(f"  Health: {health['status']}")
    print(f"  Backup count: {health['backup_count']}")
    print(f"  Scheduler running: {health['scheduler_running']}")
    
    # Start the scheduler
    print("\n1. Starting backup scheduler...")
    result = backup_module.process({'operation': 'start_scheduler'})
    
    if result['status'] == 'success':
        print(f"✓ Scheduler started: {result['data']['message']}")
        
        # Monitor for a few intervals
        print(f"\n2. Monitoring scheduler for 15 seconds...")
        start_time = time.time()
        
        while time.time() - start_time < 15:
            time.sleep(2)
            
            # Check backup count
            health = backup_module.health_check()
            print(f"  Time: {time.time() - start_time:.1f}s | Backups: {health['backup_count']}")
        
        print("\n3. Stopping scheduler...")
        result = backup_module.process({'operation': 'stop_scheduler'})
        
        if result['status'] == 'success':
            print(f"✓ Scheduler stopped: {result['data']['message']}")
        
        # Final backup count
        health = backup_module.health_check()
        print(f"\nFinal backup count: {health['backup_count']}")
        
        # List created backups
        result = backup_module.process({'operation': 'list_backups'})
        if result['status'] == 'success':
            backups = result['data']
            print(f"\nScheduled backups created:")
            for backup in backups:
                print(f"  - {backup['name']} ({backup['type']}) - {backup.get('description', 'No description')}")
    
    else:
        print(f"✗ Failed to start scheduler: {result['message']}")
    
    # Demonstrate manual scheduler control
    print("\n4. Manual scheduler control example...")
    
    # Show how to configure persistent scheduling
    persistent_config = config.copy()
    persistent_config['schedule_enabled'] = True
    persistent_config['backup_interval'] = 3600  # 1 hour
    
    print("For persistent scheduling, use config:")
    print(json.dumps(persistent_config, indent=2))
    
    # Cleanup
    backup_module.backup_system.cleanup()
    import shutil
    shutil.rmtree(temp_dir)
    
    print("\n" + "=" * 60)
    print("Scheduler example completed!")
    print("Note: Cleanup removed temporary files")
    print("=" * 60)

if __name__ == "__main__":
    main()