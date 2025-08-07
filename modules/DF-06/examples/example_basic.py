#!/usr/bin/env python3
"""
Example: Basic Backup Operations
Shows how to use DF-06 for basic backup and restore operations
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module

def main():
    """Demonstrate basic backup functionality"""
    print("=" * 60)
    print("DF-06 Backup System - Basic Operations Example")
    print("=" * 60)
    
    # Initialize module
    backup_module = Module()
    
    # Check health
    health = backup_module.health_check()
    print(f"Module Health: {health['status']}")
    print(f"Current backup count: {health['backup_count']}")
    
    # 1. Create a full backup
    print("\n1. Creating full backup...")
    result = backup_module.process({
        'operation': 'create_backup',
        'params': {
            'backup_type': 'full',
            'description': 'Example full backup'
        }
    })
    
    if result['status'] == 'success':
        backup_info = result['data']
        print(f"✓ Backup created: {backup_info['name']}")
        print(f"  Type: {backup_info['type']}")
        print(f"  Size: {backup_info['size']:,} bytes")
        print(f"  Files: {', '.join(backup_info['files'])}")
        backup_name = backup_info['name']
    else:
        print(f"✗ Backup failed: {result['message']}")
        return
    
    # 2. List all backups
    print("\n2. Listing all backups...")
    result = backup_module.process({'operation': 'list_backups'})
    
    if result['status'] == 'success':
        backups = result['data']
        print(f"Found {len(backups)} backup(s):")
        for backup in backups[:3]:  # Show first 3
            print(f"  - {backup['name']} ({backup['type']}) - {backup.get('size', 0):,} bytes")
    
    # 3. Verify the backup
    print("\n3. Verifying backup...")
    result = backup_module.process({
        'operation': 'verify_backup',
        'params': {'backup_name': backup_name}
    })
    
    if result['status'] == 'success':
        verification = result['data']
        print(f"✓ Verification status: {verification['status']}")
        print("  Checks performed:")
        for check in verification['checks']:
            status_icon = "✓" if check['status'] == 'pass' else "✗"
            print(f"    {status_icon} {check['check']}")
    
    # 4. Create an incremental backup
    print("\n4. Creating incremental backup...")
    result = backup_module.process({
        'operation': 'create_backup',
        'params': {
            'backup_type': 'incremental',
            'description': 'Example incremental backup'
        }
    })
    
    if result['status'] == 'success':
        inc_backup = result['data']
        print(f"✓ Incremental backup created: {inc_backup['name']}")
        print(f"  Size: {inc_backup['size']:,} bytes")
    
    # 5. Demonstrate restore preparation (without actually restoring)
    print("\n5. Backup restore information...")
    print(f"To restore backup '{backup_name}', use:")
    print(f"  backup_module.process({{")
    print(f"      'operation': 'restore_backup',")
    print(f"      'params': {{")
    print(f"          'backup_name': '{backup_name}',")
    print(f"          'restore_path': '/path/to/restore/location'")
    print(f"      }}")
    print(f"  }})")
    
    print("\n" + "=" * 60)
    print("Basic backup operations completed successfully!")
    print("=" * 60)

if __name__ == "__main__":
    main()