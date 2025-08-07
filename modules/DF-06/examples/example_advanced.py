#!/usr/bin/env python3
"""
Example: Advanced Backup Features
Shows advanced backup features including compression, verification, and error handling
"""

import sys
import os
import json
import tempfile
import shutil
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module import Module
from df_06 import BackupSystem

def main():
    """Demonstrate advanced backup functionality"""
    print("=" * 60)
    print("DF-06 Backup System - Advanced Features Example")
    print("=" * 60)
    
    # Create temporary environment
    temp_dir = tempfile.mkdtemp()
    test_db = os.path.join(temp_dir, 'test.db')
    backup_dir = os.path.join(temp_dir, 'backups')
    
    # Create test database
    with open(test_db, 'w') as f:
        f.write("Test database content for advanced example")
    
    print(f"Created test environment at: {temp_dir}")
    
    # Advanced configuration
    config = {
        "db_path": test_db,
        "backup_dir": backup_dir,
        "schedule_enabled": False,
        "backup_interval": 3600,
        "max_backups": 5,
        "compression": True,  # Enable compression
        "git_repo": None  # Could integrate with Git
    }
    
    config_path = os.path.join(temp_dir, 'advanced_config.json')
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    # Initialize with advanced config
    backup_module = Module(config_path)
    
    # 1. Demonstrate different backup types
    print("\n1. Creating different backup types...")
    
    backup_types = ['full', 'incremental', 'differential']
    created_backups = []
    
    for backup_type in backup_types:
        result = backup_module.process({
            'operation': 'create_backup',
            'params': {
                'backup_type': backup_type,
                'description': f'Advanced {backup_type} backup example'
            }
        })
        
        if result['status'] == 'success':
            backup_info = result['data']
            created_backups.append(backup_info['name'])
            print(f"✓ {backup_type.title()} backup: {backup_info['name']}")
            print(f"  Size: {backup_info['size']:,} bytes")
            print(f"  Checksum: {backup_info['checksum'][:16]}...")
            
            # Verify compression worked
            if config['compression']:
                print(f"  Compressed: {backup_info['path'].endswith('.zip')}")
        else:
            print(f"✗ {backup_type.title()} backup failed: {result['message']}")
    
    # 2. Comprehensive backup verification
    print(f"\n2. Comprehensive verification of {len(created_backups)} backups...")
    
    for backup_name in created_backups:
        result = backup_module.process({
            'operation': 'verify_backup',
            'params': {'backup_name': backup_name}
        })
        
        if result['status'] == 'success':
            verification = result['data']
            print(f"✓ {backup_name}: {verification['status']}")
            
            # Show detailed check results
            for check in verification['checks']:
                status_icon = "✓" if check['status'] == 'pass' else "✗"
                check_name = check['check'].replace('_', ' ').title()
                print(f"    {status_icon} {check_name}")
                
                if check['status'] == 'fail' and 'error' in check:
                    print(f"      Error: {check['error']}")
        else:
            print(f"✗ Verification failed for {backup_name}")
    
    # 3. Direct API usage for advanced features
    print(f"\n3. Direct API usage for fine-grained control...")
    
    # Create backup system directly
    backup_system = BackupSystem(config)
    
    # Create backup with custom options
    backup_info = backup_system.create_backup('full', 'Direct API backup')
    print(f"✓ Direct API backup: {backup_info['name']}")
    print(f"  Files included: {', '.join(backup_info['files'])}")
    print(f"  Status: {backup_info['status']}")
    
    # 4. Error handling demonstration
    print(f"\n4. Error handling examples...")
    
    # Try to restore non-existent backup
    result = backup_module.process({
        'operation': 'restore_backup',
        'params': {'backup_name': 'nonexistent_backup'}
    })
    
    print(f"Restore non-existent backup: {result['status']}")
    if result['status'] == 'error':
        print(f"  Expected error: {result['message']}")
    
    # Try to verify non-existent backup
    result = backup_module.process({
        'operation': 'verify_backup',
        'params': {'backup_name': 'nonexistent_backup'}
    })
    
    print(f"Verify non-existent backup: {result['status']}")
    if result['status'] == 'error':
        print(f"  Expected error: {result['data']['error']}")
    
    # 5. Performance and storage analysis
    print(f"\n5. Performance and storage analysis...")
    
    total_size = 0
    result = backup_module.process({'operation': 'list_backups'})
    
    if result['status'] == 'success':
        backups = result['data']
        
        print(f"Total backups: {len(backups)}")
        
        for backup in backups:
            size = backup.get('size', 0)
            total_size += size
            
            # Calculate compression ratio if applicable
            if backup['name'] in created_backups and config['compression']:
                print(f"  {backup['name'][:30]}... - {size:,} bytes (compressed)")
            else:
                print(f"  {backup['name'][:30]}... - {size:,} bytes")
        
        print(f"Total storage used: {total_size:,} bytes ({total_size/1024:.1f} KB)")
        
        # Calculate average backup size
        if backups:
            avg_size = total_size / len(backups)
            print(f"Average backup size: {avg_size:,.0f} bytes")
    
    # 6. Restore simulation
    print(f"\n6. Restore simulation...")
    
    if created_backups:
        backup_to_restore = created_backups[0]  # Use first backup
        restore_path = os.path.join(temp_dir, 'restored')
        
        print(f"Simulating restore of: {backup_to_restore}")
        print(f"Restore target: {restore_path}")
        
        result = backup_module.process({
            'operation': 'restore_backup',
            'params': {
                'backup_name': backup_to_restore,
                'restore_path': restore_path
            }
        })
        
        if result['status'] == 'success':
            restore_info = result['data']
            print(f"✓ Restore completed")
            print(f"  Restored files: {', '.join(restore_info['restored_files'])}")
            
            # Verify restored content
            if os.path.exists(restore_path):
                with open(restore_path, 'r') as f:
                    content = f.read()
                print(f"  Restored content length: {len(content)} characters")
                print(f"  Content preview: {content[:50]}...")
        else:
            print(f"✗ Restore failed: {result['message']}")
    
    # 7. Cleanup demonstration
    print(f"\n7. Cleanup and resource management...")
    
    # Show cleanup of old backups
    original_count = len(backup_module.backup_system.list_backups())
    print(f"Backups before cleanup: {original_count}")
    
    # Force cleanup by setting low max_backups
    backup_module.backup_system.max_backups = 2
    backup_module.backup_system._cleanup_old_backups()
    
    final_count = len(backup_module.backup_system.list_backups())
    print(f"Backups after cleanup: {final_count}")
    print(f"Cleaned up: {original_count - final_count} backups")
    
    # Module cleanup
    backup_module.backup_system.cleanup()
    
    # Remove temporary directory
    shutil.rmtree(temp_dir)
    print(f"✓ Cleaned up temporary directory: {temp_dir}")
    
    print("\n" + "=" * 60)
    print("Advanced features example completed!")
    print("Features demonstrated:")
    print("  ✓ Compressed backups")
    print("  ✓ Multiple backup types")
    print("  ✓ Comprehensive verification")
    print("  ✓ Error handling")
    print("  ✓ Performance analysis")
    print("  ✓ Restore operations")
    print("  ✓ Cleanup management")
    print("=" * 60)

if __name__ == "__main__":
    main()