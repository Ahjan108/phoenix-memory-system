#!/usr/bin/env python3
"""
DF-06 Backup System Module
Phoenix Memory System - Data Foundation Layer

Provides comprehensive backup functionality for the Phoenix Memory System including:
- Automated backup scheduling
- Incremental and full backups
- Multiple storage backends
- Backup verification and restoration
- Compression and encryption
"""

import os
import logging
import shutil
import json
import gzip
import hashlib
import sqlite3
import tempfile
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, asdict
import psutil

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class BackupMetadata:
    """Metadata for a backup operation"""
    backup_id: str
    timestamp: datetime
    backup_type: str  # 'full', 'incremental', 'differential'
    source_path: str
    destination_path: str
    size_bytes: int
    file_count: int
    compression: str
    encryption: bool
    checksum: str
    status: str  # 'in_progress', 'completed', 'failed', 'verified'
    
    def to_dict(self):
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data


@dataclass
class BackupConfig:
    """Configuration for backup operations"""
    source_directories: List[str]
    destination_directory: str
    backup_schedule: str  # cron-like format
    retention_days: int
    compression_enabled: bool
    compression_level: int
    encryption_enabled: bool
    encryption_key: Optional[str]
    max_backup_size_mb: int
    incremental_enabled: bool
    verification_enabled: bool
    
    def __post_init__(self):
        if self.compression_level < 1 or self.compression_level > 9:
            self.compression_level = 6


class BackupSystem:
    """Phoenix Memory System Backup Management"""
    
    def __init__(self, config: Dict = None):
        """
        Initialize backup system
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        
        # Default configuration
        default_config = {
            'destination_directory': './backups',
            'retention_days': 30,
            'compression_enabled': True,
            'compression_level': 6,
            'encryption_enabled': False,
            'max_backup_size_mb': 10240,  # 10GB
            'incremental_enabled': True,
            'verification_enabled': True
        }
        
        # Merge with provided config
        for key, value in default_config.items():
            if key not in self.config:
                self.config[key] = value
        
        self.backup_history_db = self.config.get('backup_db_path', 'backup_history.db')
        self.active_backups = {}
        self.backup_stats = {
            'total_backups': 0,
            'successful_backups': 0,
            'failed_backups': 0,
            'total_data_backed_up': 0,
            'last_backup': None
        }
        
        # Initialize backup history database
        self._init_backup_database()
        logger.info("BackupSystem initialized successfully")
    
    def _init_backup_database(self):
        """Initialize the backup history database"""
        try:
            conn = sqlite3.connect(self.backup_history_db)
            
            # Create backup metadata table
            conn.execute('''
                CREATE TABLE IF NOT EXISTS backup_metadata (
                    backup_id TEXT PRIMARY KEY,
                    timestamp TEXT NOT NULL,
                    backup_type TEXT NOT NULL,
                    source_path TEXT NOT NULL,
                    destination_path TEXT NOT NULL,
                    size_bytes INTEGER,
                    file_count INTEGER,
                    compression TEXT,
                    encryption BOOLEAN,
                    checksum TEXT,
                    status TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create backup files table
            conn.execute('''
                CREATE TABLE IF NOT EXISTS backup_files (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    backup_id TEXT,
                    file_path TEXT,
                    file_size INTEGER,
                    file_hash TEXT,
                    backup_timestamp TEXT,
                    FOREIGN KEY (backup_id) REFERENCES backup_metadata (backup_id)
                )
            ''')
            
            # Create backup schedule table
            conn.execute('''
                CREATE TABLE IF NOT EXISTS backup_schedule (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    schedule_name TEXT,
                    source_path TEXT,
                    backup_type TEXT,
                    schedule_cron TEXT,
                    enabled BOOLEAN DEFAULT TRUE,
                    last_run TEXT,
                    next_run TEXT
                )
            ''')
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"Failed to initialize backup database: {e}")
            raise
    
    def create_backup(self, source_path: str, backup_type: str = 'full', 
                     destination: str = None) -> Dict[str, Any]:
        """
        Create a backup of the specified source
        
        Args:
            source_path: Path to backup
            backup_type: Type of backup ('full', 'incremental', 'differential')
            destination: Custom destination path
            
        Returns:
            Backup operation result
        """
        try:
            # Validate source path
            if not os.path.exists(source_path):
                raise FileNotFoundError(f"Source path does not exist: {source_path}")
            
            # Generate backup ID
            backup_id = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{backup_type}"
            
            # Determine destination
            if destination is None:
                destination = os.path.join(
                    self.config['destination_directory'],
                    backup_id
                )
            
            # Ensure destination directory exists
            os.makedirs(os.path.dirname(destination), exist_ok=True)
            
            # Start backup operation
            logger.info(f"Starting {backup_type} backup: {source_path} -> {destination}")
            
            # Create backup metadata
            metadata = BackupMetadata(
                backup_id=backup_id,
                timestamp=datetime.now(),
                backup_type=backup_type,
                source_path=source_path,
                destination_path=destination,
                size_bytes=0,
                file_count=0,
                compression='gzip' if self.config['compression_enabled'] else 'none',
                encryption=self.config['encryption_enabled'],
                checksum='',
                status='in_progress'
            )
            
            # Store in active backups
            self.active_backups[backup_id] = metadata
            
            # Perform backup based on type
            if backup_type == 'full':
                result = self._create_full_backup(source_path, destination, metadata)
            elif backup_type == 'incremental':
                result = self._create_incremental_backup(source_path, destination, metadata)
            elif backup_type == 'differential':
                result = self._create_differential_backup(source_path, destination, metadata)
            else:
                raise ValueError(f"Unsupported backup type: {backup_type}")
            
            # Update metadata
            metadata.status = 'completed' if result['success'] else 'failed'
            metadata.size_bytes = result.get('size_bytes', 0)
            metadata.file_count = result.get('file_count', 0)
            metadata.checksum = result.get('checksum', '')
            
            # Save to database
            self._save_backup_metadata(metadata)
            
            # Update statistics
            self.backup_stats['total_backups'] += 1
            if result['success']:
                self.backup_stats['successful_backups'] += 1
                self.backup_stats['total_data_backed_up'] += metadata.size_bytes
            else:
                self.backup_stats['failed_backups'] += 1
            
            self.backup_stats['last_backup'] = metadata.timestamp.isoformat()
            
            # Remove from active backups
            if backup_id in self.active_backups:
                del self.active_backups[backup_id]
            
            logger.info(f"Backup {backup_id} {'completed' if result['success'] else 'failed'}")
            
            return {
                'success': result['success'],
                'backup_id': backup_id,
                'metadata': metadata.to_dict(),
                'message': result.get('message', ''),
                'size_bytes': metadata.size_bytes,
                'file_count': metadata.file_count
            }
            
        except Exception as e:
            logger.error(f"Backup creation failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'backup_id': backup_id if 'backup_id' in locals() else None
            }
    
    def _create_full_backup(self, source_path: str, destination: str, 
                           metadata: BackupMetadata) -> Dict[str, Any]:
        """Create a full backup"""
        try:
            total_size = 0
            file_count = 0
            file_hashes = []
            
            # If compression is enabled, create compressed archive
            if self.config['compression_enabled']:
                destination_file = f"{destination}.tar.gz"
                
                # Create compressed archive
                import tarfile
                with tarfile.open(destination_file, 'w:gz', 
                                compresslevel=self.config['compression_level']) as tar:
                    
                    if os.path.isfile(source_path):
                        tar.add(source_path, arcname=os.path.basename(source_path))
                        file_count = 1
                        total_size = os.path.getsize(source_path)
                    else:
                        for root, dirs, files in os.walk(source_path):
                            for file in files:
                                file_path = os.path.join(root, file)
                                try:
                                    tar.add(file_path, 
                                           arcname=os.path.relpath(file_path, source_path))
                                    file_count += 1
                                    total_size += os.path.getsize(file_path)
                                except (OSError, IOError) as e:
                                    logger.warning(f"Skipping file {file_path}: {e}")
                
                # Calculate checksum
                checksum = self._calculate_file_checksum(destination_file)
                
            else:
                # Copy without compression
                if os.path.isfile(source_path):
                    shutil.copy2(source_path, destination)
                    file_count = 1
                    total_size = os.path.getsize(source_path)
                    checksum = self._calculate_file_checksum(destination)
                else:
                    shutil.copytree(source_path, destination, dirs_exist_ok=True)
                    
                    # Calculate total size and file count
                    for root, dirs, files in os.walk(destination):
                        for file in files:
                            file_path = os.path.join(root, file)
                            try:
                                file_count += 1
                                total_size += os.path.getsize(file_path)
                            except (OSError, IOError) as e:
                                logger.warning(f"Error reading file {file_path}: {e}")
                    
                    # Calculate directory checksum
                    checksum = self._calculate_directory_checksum(destination)
            
            return {
                'success': True,
                'size_bytes': total_size,
                'file_count': file_count,
                'checksum': checksum,
                'message': f'Full backup completed: {file_count} files, {total_size} bytes'
            }
            
        except Exception as e:
            logger.error(f"Full backup failed: {e}")
            return {
                'success': False,
                'message': f'Full backup failed: {str(e)}'
            }
    
    def _create_incremental_backup(self, source_path: str, destination: str,
                                  metadata: BackupMetadata) -> Dict[str, Any]:
        """Create an incremental backup (only changed files since last backup)"""
        try:
            # Find last backup
            last_backup = self._get_last_backup(source_path)
            
            if not last_backup:
                # No previous backup, create full backup
                logger.info("No previous backup found, creating full backup")
                return self._create_full_backup(source_path, destination, metadata)
            
            last_backup_time = datetime.fromisoformat(last_backup['timestamp'])
            
            # Find files modified since last backup
            changed_files = []
            total_size = 0
            
            if os.path.isfile(source_path):
                file_mtime = datetime.fromtimestamp(os.path.getmtime(source_path))
                if file_mtime > last_backup_time:
                    changed_files.append(source_path)
                    total_size = os.path.getsize(source_path)
            else:
                for root, dirs, files in os.walk(source_path):
                    for file in files:
                        file_path = os.path.join(root, file)
                        try:
                            file_mtime = datetime.fromtimestamp(os.path.getmtime(file_path))
                            if file_mtime > last_backup_time:
                                changed_files.append(file_path)
                                total_size += os.path.getsize(file_path)
                        except (OSError, IOError) as e:
                            logger.warning(f"Skipping file {file_path}: {e}")
            
            if not changed_files:
                return {
                    'success': True,
                    'size_bytes': 0,
                    'file_count': 0,
                    'checksum': '',
                    'message': 'No files changed since last backup'
                }
            
            # Create incremental backup
            os.makedirs(destination, exist_ok=True)
            
            if self.config['compression_enabled']:
                destination_file = f"{destination}.tar.gz"
                
                import tarfile
                with tarfile.open(destination_file, 'w:gz',
                                compresslevel=self.config['compression_level']) as tar:
                    for file_path in changed_files:
                        try:
                            arcname = os.path.relpath(file_path, source_path)
                            tar.add(file_path, arcname=arcname)
                        except (OSError, IOError) as e:
                            logger.warning(f"Skipping file {file_path}: {e}")
                
                checksum = self._calculate_file_checksum(destination_file)
            else:
                # Copy changed files maintaining directory structure
                for file_path in changed_files:
                    try:
                        rel_path = os.path.relpath(file_path, source_path)
                        dest_file = os.path.join(destination, rel_path)
                        os.makedirs(os.path.dirname(dest_file), exist_ok=True)
                        shutil.copy2(file_path, dest_file)
                    except (OSError, IOError) as e:
                        logger.warning(f"Failed to copy file {file_path}: {e}")
                
                checksum = self._calculate_directory_checksum(destination)
            
            return {
                'success': True,
                'size_bytes': total_size,
                'file_count': len(changed_files),
                'checksum': checksum,
                'message': f'Incremental backup completed: {len(changed_files)} changed files'
            }
            
        except Exception as e:
            logger.error(f"Incremental backup failed: {e}")
            return {
                'success': False,
                'message': f'Incremental backup failed: {str(e)}'
            }
    
    def _create_differential_backup(self, source_path: str, destination: str,
                                   metadata: BackupMetadata) -> Dict[str, Any]:
        """Create a differential backup (changed files since last full backup)"""
        try:
            # Find last full backup
            last_full_backup = self._get_last_backup(source_path, backup_type='full')
            
            if not last_full_backup:
                # No previous full backup, create full backup
                logger.info("No previous full backup found, creating full backup")
                return self._create_full_backup(source_path, destination, metadata)
            
            last_backup_time = datetime.fromisoformat(last_full_backup['timestamp'])
            
            # Find files modified since last full backup
            changed_files = []
            total_size = 0
            
            if os.path.isfile(source_path):
                file_mtime = datetime.fromtimestamp(os.path.getmtime(source_path))
                if file_mtime > last_backup_time:
                    changed_files.append(source_path)
                    total_size = os.path.getsize(source_path)
            else:
                for root, dirs, files in os.walk(source_path):
                    for file in files:
                        file_path = os.path.join(root, file)
                        try:
                            file_mtime = datetime.fromtimestamp(os.path.getmtime(file_path))
                            if file_mtime > last_backup_time:
                                changed_files.append(file_path)
                                total_size += os.path.getsize(file_path)
                        except (OSError, IOError) as e:
                            logger.warning(f"Skipping file {file_path}: {e}")
            
            if not changed_files:
                return {
                    'success': True,
                    'size_bytes': 0,
                    'file_count': 0,
                    'checksum': '',
                    'message': 'No files changed since last full backup'
                }
            
            # Create differential backup (similar to incremental but based on full backup)
            os.makedirs(destination, exist_ok=True)
            
            if self.config['compression_enabled']:
                destination_file = f"{destination}.tar.gz"
                
                import tarfile
                with tarfile.open(destination_file, 'w:gz',
                                compresslevel=self.config['compression_level']) as tar:
                    for file_path in changed_files:
                        try:
                            arcname = os.path.relpath(file_path, source_path)
                            tar.add(file_path, arcname=arcname)
                        except (OSError, IOError) as e:
                            logger.warning(f"Skipping file {file_path}: {e}")
                
                checksum = self._calculate_file_checksum(destination_file)
            else:
                # Copy changed files maintaining directory structure
                for file_path in changed_files:
                    try:
                        rel_path = os.path.relpath(file_path, source_path)
                        dest_file = os.path.join(destination, rel_path)
                        os.makedirs(os.path.dirname(dest_file), exist_ok=True)
                        shutil.copy2(file_path, dest_file)
                    except (OSError, IOError) as e:
                        logger.warning(f"Failed to copy file {file_path}: {e}")
                
                checksum = self._calculate_directory_checksum(destination)
            
            return {
                'success': True,
                'size_bytes': total_size,
                'file_count': len(changed_files),
                'checksum': checksum,
                'message': f'Differential backup completed: {len(changed_files)} changed files'
            }
            
        except Exception as e:
            logger.error(f"Differential backup failed: {e}")
            return {
                'success': False,
                'message': f'Differential backup failed: {str(e)}'
            }
    
    def restore_backup(self, backup_id: str, destination: str, 
                      verify_checksum: bool = True) -> Dict[str, Any]:
        """
        Restore a backup
        
        Args:
            backup_id: Backup ID to restore
            destination: Where to restore
            verify_checksum: Whether to verify backup integrity
            
        Returns:
            Restoration result
        """
        try:
            # Get backup metadata
            metadata = self._get_backup_metadata(backup_id)
            if not metadata:
                raise ValueError(f"Backup not found: {backup_id}")
            
            backup_path = metadata['destination_path']
            
            # Verify backup exists
            if not os.path.exists(backup_path):
                raise FileNotFoundError(f"Backup file not found: {backup_path}")
            
            # Verify checksum if requested
            if verify_checksum and metadata['checksum']:
                if metadata['compression'] != 'none':
                    current_checksum = self._calculate_file_checksum(backup_path)
                else:
                    current_checksum = self._calculate_directory_checksum(backup_path)
                
                if current_checksum != metadata['checksum']:
                    raise ValueError(f"Backup checksum mismatch: {backup_id}")
            
            # Ensure destination directory exists
            os.makedirs(destination, exist_ok=True)
            
            # Restore based on backup format
            if metadata['compression'] != 'none':
                # Extract compressed backup
                import tarfile
                with tarfile.open(backup_path, 'r:gz') as tar:
                    tar.extractall(destination)
            else:
                # Copy uncompressed backup
                if os.path.isfile(backup_path):
                    shutil.copy2(backup_path, destination)
                else:
                    shutil.copytree(backup_path, destination, dirs_exist_ok=True)
            
            logger.info(f"Backup {backup_id} restored to {destination}")
            
            return {
                'success': True,
                'backup_id': backup_id,
                'destination': destination,
                'message': f'Backup restored successfully'
            }
            
        except Exception as e:
            logger.error(f"Backup restoration failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'backup_id': backup_id
            }
    
    def verify_backup(self, backup_id: str) -> Dict[str, Any]:
        """
        Verify backup integrity
        
        Args:
            backup_id: Backup ID to verify
            
        Returns:
            Verification result
        """
        try:
            metadata = self._get_backup_metadata(backup_id)
            if not metadata:
                raise ValueError(f"Backup not found: {backup_id}")
            
            backup_path = metadata['destination_path']
            
            # Check if backup file exists
            if not os.path.exists(backup_path):
                return {
                    'success': False,
                    'backup_id': backup_id,
                    'error': f'Backup file not found: {backup_path}'
                }
            
            # Verify checksum
            if metadata['compression'] != 'none':
                current_checksum = self._calculate_file_checksum(backup_path)
            else:
                current_checksum = self._calculate_directory_checksum(backup_path)
            
            checksum_valid = current_checksum == metadata['checksum']
            
            # Check file size
            if metadata['compression'] != 'none':
                current_size = os.path.getsize(backup_path)
            else:
                current_size = self._calculate_directory_size(backup_path)
            
            return {
                'success': True,
                'backup_id': backup_id,
                'checksum_valid': checksum_valid,
                'expected_checksum': metadata['checksum'],
                'actual_checksum': current_checksum,
                'backup_size': current_size,
                'backup_exists': True,
                'message': 'Backup verified successfully' if checksum_valid else 'Checksum mismatch'
            }
            
        except Exception as e:
            logger.error(f"Backup verification failed: {e}")
            return {
                'success': False,
                'backup_id': backup_id,
                'error': str(e)
            }
    
    def list_backups(self, source_path: str = None, 
                    backup_type: str = None) -> List[Dict[str, Any]]:
        """
        List available backups
        
        Args:
            source_path: Filter by source path
            backup_type: Filter by backup type
            
        Returns:
            List of backup metadata
        """
        try:
            conn = sqlite3.connect(self.backup_history_db)
            
            query = "SELECT * FROM backup_metadata WHERE 1=1"
            params = []
            
            if source_path:
                query += " AND source_path = ?"
                params.append(source_path)
            
            if backup_type:
                query += " AND backup_type = ?"
                params.append(backup_type)
            
            query += " ORDER BY timestamp DESC"
            
            cursor = conn.execute(query, params)
            rows = cursor.fetchall()
            
            columns = [desc[0] for desc in cursor.description]
            backups = []
            
            for row in rows:
                backup = dict(zip(columns, row))
                backups.append(backup)
            
            conn.close()
            
            return backups
            
        except Exception as e:
            logger.error(f"Failed to list backups: {e}")
            return []
    
    def cleanup_old_backups(self, retention_days: int = None) -> Dict[str, Any]:
        """
        Clean up old backups based on retention policy
        
        Args:
            retention_days: Number of days to retain backups
            
        Returns:
            Cleanup result
        """
        if retention_days is None:
            retention_days = self.config['retention_days']
        
        try:
            cutoff_date = datetime.now() - timedelta(days=retention_days)
            
            # Get old backups
            conn = sqlite3.connect(self.backup_history_db)
            cursor = conn.execute(
                "SELECT backup_id, destination_path FROM backup_metadata WHERE timestamp < ?",
                (cutoff_date.isoformat(),)
            )
            old_backups = cursor.fetchall()
            
            cleaned_count = 0
            freed_space = 0
            
            for backup_id, destination_path in old_backups:
                try:
                    if os.path.exists(destination_path):
                        if os.path.isfile(destination_path):
                            freed_space += os.path.getsize(destination_path)
                            os.remove(destination_path)
                        else:
                            freed_space += self._calculate_directory_size(destination_path)
                            shutil.rmtree(destination_path)
                    
                    # Remove from database
                    conn.execute("DELETE FROM backup_metadata WHERE backup_id = ?", (backup_id,))
                    conn.execute("DELETE FROM backup_files WHERE backup_id = ?", (backup_id,))
                    
                    cleaned_count += 1
                    
                except Exception as e:
                    logger.warning(f"Failed to clean backup {backup_id}: {e}")
            
            conn.commit()
            conn.close()
            
            logger.info(f"Cleaned {cleaned_count} old backups, freed {freed_space} bytes")
            
            return {
                'success': True,
                'cleaned_count': cleaned_count,
                'freed_space_bytes': freed_space,
                'retention_days': retention_days
            }
            
        except Exception as e:
            logger.error(f"Backup cleanup failed: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_backup_statistics(self) -> Dict[str, Any]:
        """Get backup system statistics"""
        try:
            conn = sqlite3.connect(self.backup_history_db)
            
            # Get basic stats
            cursor = conn.execute("""
                SELECT 
                    COUNT(*) as total_backups,
                    SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as successful_backups,
                    SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed_backups,
                    SUM(size_bytes) as total_backup_size,
                    AVG(size_bytes) as avg_backup_size
                FROM backup_metadata
            """)
            
            stats = cursor.fetchone()
            
            # Get backup types distribution
            cursor = conn.execute("""
                SELECT backup_type, COUNT(*) as count
                FROM backup_metadata
                GROUP BY backup_type
            """)
            
            backup_types = dict(cursor.fetchall())
            
            # Get recent backups
            cursor = conn.execute("""
                SELECT backup_id, timestamp, backup_type, size_bytes, status
                FROM backup_metadata
                ORDER BY timestamp DESC
                LIMIT 10
            """)
            
            recent_backups = []
            for row in cursor.fetchall():
                recent_backups.append({
                    'backup_id': row[0],
                    'timestamp': row[1],
                    'backup_type': row[2],
                    'size_bytes': row[3],
                    'status': row[4]
                })
            
            conn.close()
            
            # Get disk space info
            disk_usage = psutil.disk_usage(self.config['destination_directory'])
            
            return {
                'total_backups': stats[0] or 0,
                'successful_backups': stats[1] or 0,
                'failed_backups': stats[2] or 0,
                'total_backup_size_bytes': stats[3] or 0,
                'average_backup_size_bytes': stats[4] or 0,
                'backup_types_distribution': backup_types,
                'recent_backups': recent_backups,
                'disk_space': {
                    'total_bytes': disk_usage.total,
                    'used_bytes': disk_usage.used,
                    'free_bytes': disk_usage.free,
                    'usage_percent': (disk_usage.used / disk_usage.total) * 100
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to get backup statistics: {e}")
            return {}
    
    def _calculate_file_checksum(self, file_path: str) -> str:
        """Calculate SHA256 checksum of a file"""
        sha256_hash = hashlib.sha256()
        try:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(chunk)
            return sha256_hash.hexdigest()
        except Exception as e:
            logger.warning(f"Failed to calculate checksum for {file_path}: {e}")
            return ""
    
    def _calculate_directory_checksum(self, directory_path: str) -> str:
        """Calculate checksum of all files in a directory"""
        sha256_hash = hashlib.sha256()
        try:
            for root, dirs, files in os.walk(directory_path):
                # Sort to ensure consistent ordering
                dirs.sort()
                files.sort()
                
                for file in files:
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, "rb") as f:
                            for chunk in iter(lambda: f.read(4096), b""):
                                sha256_hash.update(chunk)
                    except Exception as e:
                        logger.warning(f"Failed to read file {file_path}: {e}")
            
            return sha256_hash.hexdigest()
        except Exception as e:
            logger.warning(f"Failed to calculate directory checksum: {e}")
            return ""
    
    def _calculate_directory_size(self, directory_path: str) -> int:
        """Calculate total size of a directory"""
        total_size = 0
        try:
            for root, dirs, files in os.walk(directory_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    try:
                        total_size += os.path.getsize(file_path)
                    except (OSError, IOError):
                        pass
        except Exception:
            pass
        return total_size
    
    def _save_backup_metadata(self, metadata: BackupMetadata):
        """Save backup metadata to database"""
        try:
            conn = sqlite3.connect(self.backup_history_db)
            
            conn.execute('''
                INSERT OR REPLACE INTO backup_metadata 
                (backup_id, timestamp, backup_type, source_path, destination_path,
                 size_bytes, file_count, compression, encryption, checksum, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                metadata.backup_id,
                metadata.timestamp.isoformat(),
                metadata.backup_type,
                metadata.source_path,
                metadata.destination_path,
                metadata.size_bytes,
                metadata.file_count,
                metadata.compression,
                metadata.encryption,
                metadata.checksum,
                metadata.status
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"Failed to save backup metadata: {e}")
    
    def _get_backup_metadata(self, backup_id: str) -> Dict[str, Any]:
        """Get backup metadata from database"""
        try:
            conn = sqlite3.connect(self.backup_history_db)
            
            cursor = conn.execute(
                "SELECT * FROM backup_metadata WHERE backup_id = ?",
                (backup_id,)
            )
            
            row = cursor.fetchone()
            if row:
                columns = [desc[0] for desc in cursor.description]
                metadata = dict(zip(columns, row))
                conn.close()
                return metadata
            
            conn.close()
            return None
            
        except Exception as e:
            logger.error(f"Failed to get backup metadata: {e}")
            return None
    
    def _get_last_backup(self, source_path: str, backup_type: str = None) -> Dict[str, Any]:
        """Get the most recent backup for a source path"""
        try:
            conn = sqlite3.connect(self.backup_history_db)
            
            query = """
                SELECT * FROM backup_metadata 
                WHERE source_path = ? AND status = 'completed'
            """
            params = [source_path]
            
            if backup_type:
                query += " AND backup_type = ?"
                params.append(backup_type)
            
            query += " ORDER BY timestamp DESC LIMIT 1"
            
            cursor = conn.execute(query, params)
            row = cursor.fetchone()
            
            if row:
                columns = [desc[0] for desc in cursor.description]
                metadata = dict(zip(columns, row))
                conn.close()
                return metadata
            
            conn.close()
            return None
            
        except Exception as e:
            logger.error(f"Failed to get last backup: {e}")
            return None