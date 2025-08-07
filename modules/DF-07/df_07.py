#!/usr/bin/env python3
"""
DF-07 Export System Module
Phoenix Memory System - Data Foundation Layer

Provides comprehensive data export functionality including:
- Multiple export formats (CSV, JSON, XML, YAML, Markdown)
- Filtered exports with advanced query support
- Batch export operations
- Custom export templates
- Data transformation and formatting
"""

import os
import json
import csv
import xml.etree.ElementTree as ET
import yaml
import logging
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional, Union, Callable
from dataclasses import dataclass, asdict
import tempfile
import zipfile

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ExportConfig:
    """Configuration for export operations"""
    format: str  # 'csv', 'json', 'xml', 'yaml', 'markdown', 'html'
    output_path: str
    include_metadata: bool = True
    compress: bool = False
    date_format: str = '%Y-%m-%d %H:%M:%S'
    encoding: str = 'utf-8'
    template: Optional[str] = None
    filters: Optional[Dict] = None
    transformations: Optional[List[Dict]] = None


@dataclass
class ExportResult:
    """Result of an export operation"""
    export_id: str
    format: str
    output_path: str
    record_count: int
    file_size: bytes
    success: bool
    error_message: Optional[str] = None
    execution_time: float = 0.0
    created_at: datetime = None


class ExportSystem:
    """Phoenix Memory System Data Export Management"""
    
    def __init__(self, config: Dict = None):
        """
        Initialize export system
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        
        # Default configuration
        default_config = {
            'db_path': 'phoenix_memory.db',
            'export_dir': './exports',
            'max_records_per_file': 100000,
            'compression_enabled': True,
            'template_dir': './templates',
            'preserve_relationships': True
        }
        
        # Merge with provided config
        for key, value in default_config.items():
            if key not in self.config:
                self.config[key] = value
        
        self.db_path = self.config['db_path']
        self.export_dir = Path(self.config['export_dir'])
        self.template_dir = Path(self.config['template_dir'])
        
        # Create directories
        self.export_dir.mkdir(exist_ok=True)
        self.template_dir.mkdir(exist_ok=True)
        
        # Export formats and their handlers
        self.format_handlers = {
            'csv': self._export_csv,
            'json': self._export_json,
            'xml': self._export_xml,
            'yaml': self._export_yaml,
            'markdown': self._export_markdown,
            'html': self._export_html,
            'xlsx': self._export_excel,
            'sql': self._export_sql
        }
        
        # Export statistics
        self.export_stats = {
            'total_exports': 0,
            'successful_exports': 0,
            'failed_exports': 0,
            'total_records_exported': 0
        }
        
        logger.info("ExportSystem initialized successfully")
    
    def export_data(self, table_name: str, export_config: ExportConfig) -> ExportResult:
        """
        Export data from a table
        
        Args:
            table_name: Name of the table to export
            export_config: Export configuration
            
        Returns:
            Export result
        """
        start_time = datetime.now()
        export_id = f"export_{start_time.strftime('%Y%m%d_%H%M%S')}_{table_name}"
        
        try:
            # Validate format
            if export_config.format not in self.format_handlers:
                raise ValueError(f"Unsupported export format: {export_config.format}")
            
            # Get data from database
            data = self._get_table_data(table_name, export_config.filters)
            
            if not data:
                logger.warning(f"No data found for export: {table_name}")
                return ExportResult(
                    export_id=export_id,
                    format=export_config.format,
                    output_path=export_config.output_path,
                    record_count=0,
                    file_size=0,
                    success=True,
                    error_message="No data to export",
                    execution_time=(datetime.now() - start_time).total_seconds(),
                    created_at=start_time
                )
            
            # Apply transformations if specified
            if export_config.transformations:
                data = self._apply_transformations(data, export_config.transformations)
            
            # Ensure output directory exists
            os.makedirs(os.path.dirname(export_config.output_path), exist_ok=True)
            
            # Export data using appropriate handler
            handler = self.format_handlers[export_config.format]
            handler(data, export_config)
            
            # Get file size
            file_size = os.path.getsize(export_config.output_path) if os.path.exists(export_config.output_path) else 0
            
            # Compress if requested
            if export_config.compress:
                compressed_path = f"{export_config.output_path}.zip"
                with zipfile.ZipFile(compressed_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    zipf.write(export_config.output_path, os.path.basename(export_config.output_path))
                
                # Remove original file and update path
                os.remove(export_config.output_path)
                export_config.output_path = compressed_path
                file_size = os.path.getsize(compressed_path)
            
            # Update statistics
            self.export_stats['total_exports'] += 1
            self.export_stats['successful_exports'] += 1
            self.export_stats['total_records_exported'] += len(data)
            
            execution_time = (datetime.now() - start_time).total_seconds()
            logger.info(f"Export completed: {export_id} ({len(data)} records, {file_size} bytes)")
            
            return ExportResult(
                export_id=export_id,
                format=export_config.format,
                output_path=export_config.output_path,
                record_count=len(data),
                file_size=file_size,
                success=True,
                execution_time=execution_time,
                created_at=start_time
            )
            
        except Exception as e:
            self.export_stats['total_exports'] += 1
            self.export_stats['failed_exports'] += 1
            
            execution_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"Export failed: {export_id} - {e}")
            
            return ExportResult(
                export_id=export_id,
                format=export_config.format,
                output_path=export_config.output_path,
                record_count=0,
                file_size=0,
                success=False,
                error_message=str(e),
                execution_time=execution_time,
                created_at=start_time
            )
    
    def export_filtered_data(self, query: str, export_config: ExportConfig) -> ExportResult:
        """
        Export data using a custom SQL query
        
        Args:
            query: SQL query to execute
            export_config: Export configuration
            
        Returns:
            Export result
        """
        start_time = datetime.now()
        export_id = f"export_query_{start_time.strftime('%Y%m%d_%H%M%S')}"
        
        try:
            # Execute custom query
            data = self._execute_query(query)
            
            if not data:
                return ExportResult(
                    export_id=export_id,
                    format=export_config.format,
                    output_path=export_config.output_path,
                    record_count=0,
                    file_size=0,
                    success=True,
                    error_message="No data returned from query",
                    execution_time=(datetime.now() - start_time).total_seconds(),
                    created_at=start_time
                )
            
            # Apply transformations if specified
            if export_config.transformations:
                data = self._apply_transformations(data, export_config.transformations)
            
            # Ensure output directory exists
            os.makedirs(os.path.dirname(export_config.output_path), exist_ok=True)
            
            # Export data
            handler = self.format_handlers[export_config.format]
            handler(data, export_config)
            
            # Get file size and handle compression
            file_size = os.path.getsize(export_config.output_path)
            
            if export_config.compress:
                compressed_path = f"{export_config.output_path}.zip"
                with zipfile.ZipFile(compressed_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    zipf.write(export_config.output_path, os.path.basename(export_config.output_path))
                
                os.remove(export_config.output_path)
                export_config.output_path = compressed_path
                file_size = os.path.getsize(compressed_path)
            
            # Update statistics
            self.export_stats['total_exports'] += 1
            self.export_stats['successful_exports'] += 1
            self.export_stats['total_records_exported'] += len(data)
            
            execution_time = (datetime.now() - start_time).total_seconds()
            logger.info(f"Filtered export completed: {export_id}")
            
            return ExportResult(
                export_id=export_id,
                format=export_config.format,
                output_path=export_config.output_path,
                record_count=len(data),
                file_size=file_size,
                success=True,
                execution_time=execution_time,
                created_at=start_time
            )
            
        except Exception as e:
            self.export_stats['total_exports'] += 1
            self.export_stats['failed_exports'] += 1
            
            execution_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"Filtered export failed: {export_id} - {e}")
            
            return ExportResult(
                export_id=export_id,
                format=export_config.format,
                output_path=export_config.output_path,
                record_count=0,
                file_size=0,
                success=False,
                error_message=str(e),
                execution_time=execution_time,
                created_at=start_time
            )
    
    def batch_export(self, tables: List[str], base_config: ExportConfig) -> List[ExportResult]:
        """
        Export multiple tables in batch
        
        Args:
            tables: List of table names to export
            base_config: Base configuration for all exports
            
        Returns:
            List of export results
        """
        results = []
        
        for table in tables:
            # Create config for this table
            table_config = ExportConfig(
                format=base_config.format,
                output_path=base_config.output_path.replace('{table}', table),
                include_metadata=base_config.include_metadata,
                compress=base_config.compress,
                date_format=base_config.date_format,
                encoding=base_config.encoding,
                template=base_config.template,
                filters=base_config.filters,
                transformations=base_config.transformations
            )
            
            # Export table
            result = self.export_data(table, table_config)
            results.append(result)
        
        return results
    
    def get_available_tables(self) -> List[str]:
        """Get list of available tables for export"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            )
            tables = [row[0] for row in cursor.fetchall()]
            conn.close()
            return tables
        except Exception as e:
            logger.error(f"Failed to get table list: {e}")
            return []
    
    def get_table_schema(self, table_name: str) -> Dict[str, Any]:
        """Get schema information for a table"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.execute(f"PRAGMA table_info({table_name})")
            columns = []
            for row in cursor.fetchall():
                columns.append({
                    'name': row[1],
                    'type': row[2],
                    'not_null': bool(row[3]),
                    'default_value': row[4],
                    'primary_key': bool(row[5])
                })
            
            # Get row count
            cursor = conn.execute(f"SELECT COUNT(*) FROM {table_name}")
            row_count = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'table_name': table_name,
                'columns': columns,
                'row_count': row_count
            }
        except Exception as e:
            logger.error(f"Failed to get table schema: {e}")
            return {}
    
    def create_export_template(self, template_name: str, template_content: str, 
                             format_type: str) -> bool:
        """Create a custom export template"""
        try:
            template_path = self.template_dir / f"{template_name}.{format_type}"
            with open(template_path, 'w', encoding='utf-8') as f:
                f.write(template_content)
            
            logger.info(f"Export template created: {template_name}")
            return True
        except Exception as e:
            logger.error(f"Failed to create template: {e}")
            return False
    
    def _get_table_data(self, table_name: str, filters: Dict = None) -> List[Dict[str, Any]]:
        """Get data from a table with optional filters"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            
            query = f"SELECT * FROM {table_name}"
            params = []
            
            if filters:
                conditions = []
                for field, value in filters.items():
                    if isinstance(value, dict):
                        # Handle operators like {'gt': 100}, {'like': '%pattern%'}
                        for operator, operand in value.items():
                            if operator == 'gt':
                                conditions.append(f"{field} > ?")
                                params.append(operand)
                            elif operator == 'lt':
                                conditions.append(f"{field} < ?")
                                params.append(operand)
                            elif operator == 'like':
                                conditions.append(f"{field} LIKE ?")
                                params.append(operand)
                            elif operator == 'in':
                                placeholders = ','.join(['?' for _ in operand])
                                conditions.append(f"{field} IN ({placeholders})")
                                params.extend(operand)
                    else:
                        conditions.append(f"{field} = ?")
                        params.append(value)
                
                if conditions:
                    query += " WHERE " + " AND ".join(conditions)
            
            cursor = conn.execute(query, params)
            rows = cursor.fetchall()
            
            # Convert to list of dictionaries
            data = [dict(row) for row in rows]
            
            conn.close()
            return data
            
        except Exception as e:
            logger.error(f"Failed to get table data: {e}")
            return []
    
    def _execute_query(self, query: str) -> List[Dict[str, Any]]:
        """Execute a custom SQL query"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            
            cursor = conn.execute(query)
            rows = cursor.fetchall()
            
            data = [dict(row) for row in rows]
            
            conn.close()
            return data
            
        except Exception as e:
            logger.error(f"Failed to execute query: {e}")
            return []
    
    def _apply_transformations(self, data: List[Dict], transformations: List[Dict]) -> List[Dict]:
        """Apply data transformations"""
        try:
            for transform in transformations:
                transform_type = transform.get('type')
                
                if transform_type == 'rename_field':
                    old_name = transform['old_name']
                    new_name = transform['new_name']
                    for row in data:
                        if old_name in row:
                            row[new_name] = row.pop(old_name)
                
                elif transform_type == 'format_date':
                    field = transform['field']
                    format_string = transform['format']
                    for row in data:
                        if field in row and row[field]:
                            try:
                                if isinstance(row[field], str):
                                    # Parse existing date string
                                    dt = datetime.fromisoformat(row[field].replace('Z', '+00:00'))
                                    row[field] = dt.strftime(format_string)
                            except:
                                pass  # Keep original value if parsing fails
                
                elif transform_type == 'add_field':
                    field = transform['field']
                    value = transform['value']
                    for row in data:
                        row[field] = value
                
                elif transform_type == 'filter_fields':
                    allowed_fields = transform['fields']
                    for row in data:
                        keys_to_remove = [k for k in row.keys() if k not in allowed_fields]
                        for key in keys_to_remove:
                            del row[key]
            
            return data
            
        except Exception as e:
            logger.error(f"Failed to apply transformations: {e}")
            return data
    
    def _export_csv(self, data: List[Dict], config: ExportConfig):
        """Export data to CSV format"""
        if not data:
            return
        
        with open(config.output_path, 'w', newline='', encoding=config.encoding) as csvfile:
            fieldnames = data[0].keys()
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
    
    def _export_json(self, data: List[Dict], config: ExportConfig):
        """Export data to JSON format"""
        export_data = {
            'data': data,
            'record_count': len(data),
            'exported_at': datetime.now().strftime(config.date_format)
        } if config.include_metadata else data
        
        with open(config.output_path, 'w', encoding=config.encoding) as jsonfile:
            json.dump(export_data, jsonfile, indent=2, default=str)
    
    def _export_xml(self, data: List[Dict], config: ExportConfig):
        """Export data to XML format"""
        root = ET.Element('export')
        
        if config.include_metadata:
            metadata = ET.SubElement(root, 'metadata')
            ET.SubElement(metadata, 'record_count').text = str(len(data))
            ET.SubElement(metadata, 'exported_at').text = datetime.now().strftime(config.date_format)
        
        records = ET.SubElement(root, 'records')
        
        for item in data:
            record = ET.SubElement(records, 'record')
            for key, value in item.items():
                element = ET.SubElement(record, key.replace(' ', '_'))
                element.text = str(value) if value is not None else ''
        
        tree = ET.ElementTree(root)
        tree.write(config.output_path, encoding=config.encoding, xml_declaration=True)
    
    def _export_yaml(self, data: List[Dict], config: ExportConfig):
        """Export data to YAML format"""
        export_data = {
            'metadata': {
                'record_count': len(data),
                'exported_at': datetime.now().strftime(config.date_format)
            },
            'data': data
        } if config.include_metadata else data
        
        with open(config.output_path, 'w', encoding=config.encoding) as yamlfile:
            yaml.dump(export_data, yamlfile, default_flow_style=False)
    
    def _export_markdown(self, data: List[Dict], config: ExportConfig):
        """Export data to Markdown table format"""
        if not data:
            return
        
        with open(config.output_path, 'w', encoding=config.encoding) as mdfile:
            if config.include_metadata:
                mdfile.write(f"# Data Export\n\n")
                mdfile.write(f"- Records: {len(data)}\n")
                mdfile.write(f"- Exported: {datetime.now().strftime(config.date_format)}\n\n")
            
            # Table header
            headers = list(data[0].keys())
            mdfile.write("| " + " | ".join(headers) + " |\n")
            mdfile.write("| " + " | ".join(['---'] * len(headers)) + " |\n")
            
            # Table rows
            for row in data:
                values = [str(row.get(h, '')) for h in headers]
                mdfile.write("| " + " | ".join(values) + " |\n")
    
    def _export_html(self, data: List[Dict], config: ExportConfig):
        """Export data to HTML table format"""
        if not data:
            return
        
        with open(config.output_path, 'w', encoding=config.encoding) as htmlfile:
            htmlfile.write("<!DOCTYPE html>\n<html>\n<head>\n")
            htmlfile.write("<title>Data Export</title>\n")
            htmlfile.write("<style>table { border-collapse: collapse; width: 100%; }")
            htmlfile.write("th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }")
            htmlfile.write("th { background-color: #f2f2f2; }</style>\n")
            htmlfile.write("</head>\n<body>\n")
            
            if config.include_metadata:
                htmlfile.write(f"<h1>Data Export</h1>\n")
                htmlfile.write(f"<p>Records: {len(data)}</p>\n")
                htmlfile.write(f"<p>Exported: {datetime.now().strftime(config.date_format)}</p>\n")
            
            htmlfile.write("<table>\n<thead>\n<tr>\n")
            headers = list(data[0].keys())
            for header in headers:
                htmlfile.write(f"<th>{header}</th>\n")
            htmlfile.write("</tr>\n</thead>\n<tbody>\n")
            
            for row in data:
                htmlfile.write("<tr>\n")
                for header in headers:
                    value = row.get(header, '')
                    htmlfile.write(f"<td>{str(value)}</td>\n")
                htmlfile.write("</tr>\n")
            
            htmlfile.write("</tbody>\n</table>\n</body>\n</html>")
    
    def _export_excel(self, data: List[Dict], config: ExportConfig):
        """Export data to Excel format (simplified - would need openpyxl in production)"""
        # For now, export as CSV with .xlsx extension
        # In production, use openpyxl library
        self._export_csv(data, config)
    
    def _export_sql(self, data: List[Dict], config: ExportConfig):
        """Export data as SQL INSERT statements"""
        if not data:
            return
        
        # Extract table name from output path
        table_name = Path(config.output_path).stem
        
        with open(config.output_path, 'w', encoding=config.encoding) as sqlfile:
            if config.include_metadata:
                sqlfile.write(f"-- Data Export\n")
                sqlfile.write(f"-- Records: {len(data)}\n")
                sqlfile.write(f"-- Exported: {datetime.now().strftime(config.date_format)}\n\n")
            
            headers = list(data[0].keys())
            
            for row in data:
                values = []
                for header in headers:
                    value = row.get(header, '')
                    if isinstance(value, str):
                        values.append(f"'{value.replace(\"'\", \"''\")}'")
                    elif value is None:
                        values.append('NULL')
                    else:
                        values.append(str(value))
                
                columns = ', '.join(headers)
                values_str = ', '.join(values)
                sqlfile.write(f"INSERT INTO {table_name} ({columns}) VALUES ({values_str});\n")
    
    def get_export_statistics(self) -> Dict[str, Any]:
        """Get export system statistics"""
        return {
            'total_exports': self.export_stats['total_exports'],
            'successful_exports': self.export_stats['successful_exports'],
            'failed_exports': self.export_stats['failed_exports'],
            'success_rate': (self.export_stats['successful_exports'] / max(self.export_stats['total_exports'], 1)) * 100,
            'total_records_exported': self.export_stats['total_records_exported'],
            'supported_formats': list(self.format_handlers.keys())
        }
    
    def cleanup(self):
        """Cleanup resources"""
        logger.info("ExportSystem cleanup completed")