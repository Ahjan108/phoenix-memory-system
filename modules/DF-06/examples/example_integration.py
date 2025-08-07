#!/usr/bin/env python3
"""
Integration Example: DF-06 Backup System
Phoenix Memory System

This example demonstrates integration with other Phoenix modules.
"""

import os
import sys
import tempfile
import shutil
import json

# Add the module path to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from df_06 import BackupSystem
from module import Module


def create_phoenix_system_backup():
    """Demonstrate backing up a Phoenix Memory System installation"""
    print("=== Phoenix System Backup Integration ===\n")
    
    # Simulate Phoenix system directories
    phoenix_root = tempfile.mkdtemp(prefix='phoenix_system_')
    
    # Create simulated Phoenix structure
    directories = {
        'modules': [
            'DF-01/module.py', 'DF-01/df_01.py', 'DF-01/README.md',
            'DF-02/module.py', 'DF-02/df_02.py', 'DF-02/README.md',
            'AI-01/module.py', 'AI-01/ai_01.py', 'AI-01/README.md'
        ],
        'data': [
            'phoenix_memory.db', 'backup_history.db', 'user_profiles.db'
        ],
        'config': [
            'system_config.json', 'backup_config.json', 'logging.conf'
        ],
        'logs': [
            'system.log', 'backup.log', 'error.log'
        ]
    }
    
    # Create directory structure
    for dir_name, files in directories.items():
        dir_path = os.path.join(phoenix_root, dir_name)
        os.makedirs(dir_path, exist_ok=True)
        
        for file_name in files:
            file_path = os.path.join(phoenix_root, dir_name, file_name)
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            with open(file_path, 'w') as f:
                if file_name.endswith('.py'):
                    f.write(f'# {file_name}\nprint("Phoenix module file")')
                elif file_name.endswith('.json'):
                    f.write(f'{{"file": "{file_name}", "type": "config"}}')
                elif file_name.endswith('.db'):
                    f.write(f'-- SQLite database: {file_name}')
                else:
                    f.write(f'Phoenix system file: {file_name}')
    
    print(f"Created simulated Phoenix system at: {phoenix_root}")
    
    try:
        # Initialize backup system
        backup_system = BackupSystem({
            'compression_enabled': True,
            'verification_enabled': True
        })
        
        print("\n1. Creating full system backup...")
        
        # Backup different components separately
        component_backups = {}
        
        for component in ['modules', 'data', 'config', 'logs']:
            component_path = os.path.join(phoenix_root, component)
            
            backup_result = backup_system.create_backup(
                source_path=component_path,
                backup_type='full'
            )
            
            if backup_result['success']:
                component_backups[component] = backup_result
                print(f"   ✓ {component}: {backup_result['file_count']} files, {backup_result['size_bytes']} bytes")
            else:
                print(f"   ✗ {component}: {backup_result.get('error', 'Unknown error')}")
        
        print(f"\n2. Backup summary:")
        total_files = sum(backup['file_count'] for backup in component_backups.values())
        total_size = sum(backup['size_bytes'] for backup in component_backups.values())
        print(f"   Total files backed up: {total_files}")
        print(f"   Total backup size: {total_size} bytes ({total_size / (1024*1024):.2f} MB)")
        
        # Simulate integration with other modules
        print(f"\n3. Integration with Phoenix modules:")
        
        # Create backup metadata for other modules to use
        backup_metadata = {
            'backup_timestamp': backup_result['metadata']['timestamp'],
            'system_components': list(component_backups.keys()),
            'backup_ids': {comp: backup['backup_id'] for comp, backup in component_backups.items()},
            'total_files': total_files,
            'total_size_bytes': total_size,
            'backup_status': 'completed'
        }
        
        # Save metadata that other modules could read
        metadata_file = os.path.join(phoenix_root, 'backup_metadata.json')
        with open(metadata_file, 'w') as f:
            json.dump(backup_metadata, f, indent=2)
        
        print(f"   ✓ Backup metadata saved for integration")
        print(f"   ✓ Other modules can read backup status from metadata")
        
        # Demonstrate scheduled backup simulation
        print(f"\n4. Simulating scheduled backup workflow:")
        
        # Check if incremental backup is needed
        data_component = os.path.join(phoenix_root, 'data')
        
        # Simulate data changes
        with open(os.path.join(data_component, 'phoenix_memory.db'), 'a') as f:
            f.write('\n-- New data entry added')
        
        # Create incremental backup of changed data
        incremental_result = backup_system.create_backup(
            source_path=data_component,
            backup_type='incremental'
        )
        
        if incremental_result['success']:
            print(f"   ✓ Incremental backup: {incremental_result['file_count']} changed files")
            print(f"   ✓ Backup efficiency: {incremental_result['size_bytes'] / component_backups['data']['size_bytes']:.2%} of full backup")
        
        # Get comprehensive statistics
        print(f"\n5. System backup statistics:")
        stats = backup_system.get_backup_statistics()
        
        print(f"   Total backups in system: {stats['total_backups']}")
        print(f"   Success rate: {stats['successful_backups'] / stats['total_backups'] * 100:.1f}%")
        
        if 'backup_types_distribution' in stats:
            print(f"   Backup type distribution:")
            for backup_type, count in stats['backup_types_distribution'].items():
                print(f"     - {backup_type}: {count}")
        
    finally:
        # Clean up
        shutil.rmtree(phoenix_root)


def example_disaster_recovery_simulation():
    """Simulate a disaster recovery scenario"""
    print("\n=== Disaster Recovery Simulation ===\n")
    
    # Create "production" system
    production_dir = tempfile.mkdtemp(prefix='production_system_')
    recovery_dir = tempfile.mkdtemp(prefix='recovery_system_')
    
    # Create critical system files
    critical_files = {
        'database/users.db': 'PRAGMA foreign_keys=ON;\nCREATE TABLE users(id INTEGER PRIMARY KEY, name TEXT);',
        'config/app.conf': '[app]\nname=Phoenix\nversion=1.0\ndebug=false',
        'secrets/api_keys.txt': 'API_KEY_1=secret123\nAPI_KEY_2=secret456',
        'logs/access.log': '2024-01-01 10:00:00 GET /api/users 200\n2024-01-01 10:01:00 POST /api/users 201'
    }
    
    for file_path, content in critical_files.items():
        full_path = os.path.join(production_dir, file_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, 'w') as f:
            f.write(content)
    
    try:
        backup_system = BackupSystem({
            'compression_enabled': True,
            'verification_enabled': True
        })
        
        print("1. Creating disaster recovery backup...")
        
        # Create full backup
        backup_result = backup_system.create_backup(
            source_path=production_dir,
            backup_type='full'
        )
        
        if backup_result['success']:
            backup_id = backup_result['backup_id']
            print(f"   ✓ DR backup created: {backup_id}")
            print(f"   ✓ Critical files backed up: {backup_result['file_count']}")
            
            # Verify backup integrity
            verification = backup_system.verify_backup(backup_id)
            print(f"   ✓ Backup integrity verified: {verification['checksum_valid']}")
            
            print(f"\n2. Simulating disaster (data loss)...")
            # Simulate disaster by removing production directory
            shutil.rmtree(production_dir)
            print(f"   ✗ Production system lost!")
            
            print(f"\n3. Performing disaster recovery...")
            # Restore from backup
            restore_result = backup_system.restore_backup(
                backup_id=backup_id,
                destination=recovery_dir,
                verify_checksum=True
            )
            
            if restore_result['success']:
                print(f"   ✓ System restored to: {recovery_dir}")
                
                # Verify critical files are restored
                print(f"\n4. Verifying critical system components...")
                all_restored = True
                
                for file_path, expected_content in critical_files.items():
                    restored_file = os.path.join(recovery_dir, file_path)
                    
                    if os.path.exists(restored_file):
                        with open(restored_file, 'r') as f:
                            restored_content = f.read()
                        
                        if restored_content == expected_content:
                            print(f"   ✓ {file_path}: Restored correctly")
                        else:
                            print(f"   ✗ {file_path}: Content mismatch")
                            all_restored = False
                    else:
                        print(f"   ✗ {file_path}: Not found")
                        all_restored = False
                
                if all_restored:
                    print(f"\n   ✅ DISASTER RECOVERY SUCCESSFUL!")
                    print(f"   ✅ All critical components restored")
                    print(f"   ✅ System ready for operation")
                else:
                    print(f"\n   ❌ DISASTER RECOVERY INCOMPLETE!")
                    print(f"   ❌ Some components missing or corrupted")
            else:
                print(f"   ✗ Recovery failed: {restore_result.get('error', 'Unknown error')}")
        
    finally:
        # Clean up
        for directory in [production_dir, recovery_dir]:
            if os.path.exists(directory):
                shutil.rmtree(directory)


def example_module_interface_integration():
    """Demonstrate integration through module interface"""
    print("\n=== Module Interface Integration ===\n")
    
    source_dir = tempfile.mkdtemp(prefix='module_integration_')
    
    # Create integration test files
    with open(os.path.join(source_dir, 'integration.txt'), 'w') as f:
        f.write('Integration test data')
    
    try:
        # Use module interface
        module = Module()
        
        print("1. Module health check...")
        health = module.health_check()
        print(f"   Status: {health['status']}")
        print(f"   Module: {health['module']} v{health['version']}")
        
        print(f"\n2. Creating backup via module interface...")
        result = module.process({
            'operation': 'create_backup',
            'params': {
                'source_path': source_dir,
                'backup_type': 'full'
            }
        })
        
        if result['status'] == 'success':
            backup_id = result['result']['backup_id']
            print(f"   ✓ Backup created: {backup_id}")
            
            # Demonstrate scheduling (conceptual)
            print(f"\n3. Setting up backup schedule...")
            schedule_result = module.process({
                'operation': 'schedule_backup',
                'params': {
                    'source_path': source_dir,
                    'schedule_name': 'daily_integration_backup',
                    'backup_type': 'incremental'
                }
            })
            
            if schedule_result['status'] == 'success':
                print(f"   ✓ Schedule configured: {schedule_result['result']['schedule_name']}")
                print(f"   ✓ Integration with scheduler: Ready")
            
            # Get statistics for monitoring integration
            print(f"\n4. Getting statistics for monitoring...")
            stats_result = module.process({'operation': 'get_statistics'})
            
            if stats_result['status'] == 'success':
                stats = stats_result['result']
                
                # This data could be sent to monitoring systems
                monitoring_data = {
                    'backup_system_health': 'healthy',
                    'total_backups': stats['total_backups'],
                    'success_rate': stats['successful_backups'] / stats['total_backups'] if stats['total_backups'] > 0 else 0,
                    'disk_usage_percent': stats.get('disk_space', {}).get('usage_percent', 0)
                }
                
                print(f"   ✓ Monitoring data generated:")
                for key, value in monitoring_data.items():
                    print(f"     - {key}: {value}")
        
    finally:
        shutil.rmtree(source_dir)


def main():
    """Main integration example execution"""
    print("DF-06 Backup System - Integration Examples")
    print("=" * 47)
    
    try:
        create_phoenix_system_backup()
        example_disaster_recovery_simulation()
        example_module_interface_integration()
        
        print("\n=== Integration examples completed! ===")
        
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()