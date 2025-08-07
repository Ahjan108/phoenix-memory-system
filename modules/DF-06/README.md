# DF-06 Backup System Module

Phoenix Memory System - Data Foundation Layer

## Overview

The DF-06 Backup System provides comprehensive backup and restore functionality for the Phoenix Memory System. It supports automated scheduled backups, version control integration, incremental backups, and full restore capabilities.

## Features

- **Automated Backups**: Scheduled backups with configurable intervals
- **Multiple Backup Types**: Full, incremental, and differential backups
- **Compression**: Optional ZIP compression to save storage space
- **Version Control**: Git integration for backup versioning
- **Verification**: Backup integrity checking with checksums
- **Restore**: Complete restore functionality with rollback support
- **Cleanup**: Automatic cleanup of old backups beyond retention limit

## Configuration

```json
{
  "db_path": "phoenix_memory.db",
  "backup_dir": "backups",
  "schedule_enabled": false,
  "backup_interval": 3600,
  "max_backups": 50,
  "compression": true,
  "git_repo": "/path/to/git/repo"
}
```

### Configuration Options

- `db_path`: Path to the database file to backup
- `backup_dir`: Directory to store backups
- `schedule_enabled`: Enable automatic scheduled backups
- `backup_interval`: Interval between scheduled backups (seconds)
- `max_backups`: Maximum number of backups to retain
- `compression`: Enable ZIP compression for backups
- `git_repo`: Optional Git repository path for version control

## Usage

### Standard Interface

```python
from module import Module

# Initialize with config
backup_module = Module('config.json')

# Check health
health = backup_module.health_check()
print(f"Status: {health['status']}")

# Create a backup
result = backup_module.process({
    'operation': 'create_backup',
    'params': {
        'backup_type': 'full',
        'description': 'Daily backup'
    }
})

# List all backups
result = backup_module.process({'operation': 'list_backups'})
backups = result['data']

# Restore a backup
result = backup_module.process({
    'operation': 'restore_backup',
    'params': {
        'backup_name': 'backup_full_20240101_120000',
        'restore_path': '/path/to/restore'
    }
})
```

### Direct API Usage

```python
from df_06 import BackupSystem

# Initialize backup system
config = {
    'db_path': 'phoenix_memory.db',
    'backup_dir': 'backups',
    'compression': True
}
backup_system = BackupSystem(config)

# Create backup
backup_info = backup_system.create_backup('full', 'Manual backup')

# List backups
backups = backup_system.list_backups()

# Verify backup
verification = backup_system.verify_backup(backup_info['name'])

# Restore backup
restore_info = backup_system.restore_backup(backup_info['name'])
```

## Available Operations

### create_backup
Create a new backup of the database and related files.

**Parameters:**
- `backup_type`: Type of backup ('full', 'incremental', 'differential')
- `description`: Optional description for the backup

**Returns:**
- Backup information including name, size, checksum, and status

### restore_backup
Restore from an existing backup.

**Parameters:**
- `backup_name`: Name of the backup to restore
- `restore_path`: Optional custom restore path

**Returns:**
- Restore information including restored files and status

### list_backups
List all available backups sorted by timestamp.

**Returns:**
- Array of backup information objects

### verify_backup
Verify the integrity of a backup.

**Parameters:**
- `backup_name`: Name of the backup to verify

**Returns:**
- Verification results with detailed checks

### start_scheduler
Start the automated backup scheduler.

**Returns:**
- Status message

### stop_scheduler
Stop the automated backup scheduler.

**Returns:**
- Status message

## Backup Types

### Full Backup
Complete backup of all database files and configurations.
- Copies entire database file
- Includes logs and configuration files
- Suitable for disaster recovery

### Incremental Backup
Backup only changes since the last backup.
- Uses SQLite backup API for efficiency
- Smaller backup sizes
- Faster backup process

### Differential Backup
Backup changes since the last full backup.
- Middle ground between full and incremental
- Easier restore process than incremental

## Scheduler

The backup scheduler runs in a background thread and creates automatic backups at configured intervals.

```python
# Enable scheduler in config
config = {
    'schedule_enabled': True,
    'backup_interval': 3600  # 1 hour
}

# Or control manually
backup_system.start_scheduler()
backup_system.stop_scheduler()
```

## Git Integration

When `git_repo` is configured, backups are automatically committed to the Git repository:

```python
config = {
    'git_repo': '/path/to/backup/repo'
}

# Backups will be automatically added and committed
backup_info = backup_system.create_backup('full', 'Daily backup')
```

## Error Handling

The backup system includes comprehensive error handling:

- Database lock detection and retry
- Missing file handling
- Corruption detection during verification
- Graceful degradation when Git operations fail
- Automatic cleanup on errors

## Security Considerations

- Backups preserve file permissions
- Checksums prevent tampering detection
- Git integration provides audit trail
- Automatic cleanup prevents disk space exhaustion

## Performance

- Incremental backups minimize I/O impact
- Background scheduler doesn't block operations
- Compression reduces storage requirements
- Parallel verification for large backups

## Testing

Run the test suite to verify functionality:

```bash
python test_df_06.py
```

The test suite includes:
- Backup creation and restoration
- Scheduler functionality
- Verification and integrity checks
- Error handling scenarios
- Performance validation

## Examples

See the `examples/` directory for complete usage examples:

- `example_basic.py`: Basic backup and restore operations
- `example_scheduler.py`: Automated backup scheduling
- `example_advanced.py`: Advanced features and error handling

## Dependencies

- `pathlib`: Path manipulation
- `hashlib`: Checksum calculation
- `zipfile`: Backup compression
- `sqlite3`: Database operations
- `subprocess`: Git integration
- `threading`: Background scheduler

## Error Codes

- `backup_failed`: Backup creation failed
- `restore_failed`: Restore operation failed
- `verification_failed`: Backup verification failed
- `scheduler_error`: Scheduler operation failed
- `git_error`: Git operation failed (non-fatal)

## Troubleshooting

### Backup Creation Fails
- Check disk space in backup directory
- Verify database file is not locked
- Ensure backup directory permissions

### Restore Fails
- Verify backup exists and is valid
- Check target location permissions
- Ensure no processes are using target files

### Scheduler Not Working
- Check `schedule_enabled` configuration
- Verify backup interval is reasonable
- Check logs for error messages

### Git Integration Issues
- Verify Git repository exists
- Check Git credentials and permissions
- Ensure Git is installed and accessible

## License

Phoenix Memory System - Data Foundation Layer
Copyright (c) 2024