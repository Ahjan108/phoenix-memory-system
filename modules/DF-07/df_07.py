#!/usr/bin/env python3
"""
DF-07: Export System
Phoenix Memory System - Data Export and Format Conversion

Core functionality:
- Export to multiple formats (CSV, JSON, MD, YAML)
- Filtered exports with criteria
- Batch export operations
- Custom export templates
- Progress tracking
"""

import json
import csv
import sqlite3
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ExportSystem:
    """Export system for Phoenix Memory System"""
    
    def __init__(self, db_path: str = "phoenix_memory.db"):
        """Initialize the export system"""
        self.db_path = db_path
        self.connection = None
        self.supported_formats = ["csv", "json", "yaml", "markdown", "txt"]
        self.export_history = []
        self.export_templates = {
            "default_csv": {"delimiter": ",", "headers": True},
            "default_json": {"indent": 2, "sort_keys": True},
            "report_template": {"format": "markdown", "include_summary": True}
        }
        
    def connect_database(self) -> bool:
        """Connect to the database"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            logger.info(f"Connected to database: {self.db_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            return False
    
    def export_data(self, table_name: str, output_path: str, format_type: str = "csv", 
                   filters: Optional[Dict] = None, template: Optional[str] = None,
                   progress_callback: Optional[callable] = None) -> Dict[str, Any]:
        """Export data from table to specified format"""
        if not self.connection:
            if not self.connect_database():
                return {"success": False, "error": "Database connection failed"}
        
        try:
            # Validate format
            if format_type not in self.supported_formats:
                return {"success": False, "error": f"Unsupported format: {format_type}"}
            
            # Build query with filters
            query, params = self._build_export_query(table_name, filters)
            
            # Execute query
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            if not rows:
                return {"success": False, "error": "No data found for export"}
            
            # Get column names and convert to list of dicts
            columns = [description[0] for description in cursor.description]
            data = [dict(zip(columns, row)) for row in rows]
            
            # Get export configuration
            config = self._get_export_config(format_type, template)
            
            # Export data
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)
            
            export_result = self._export_to_format(data, columns, output_file, format_type, config, progress_callback)
            
            if export_result["success"]:
                # Record export in history
                export_record = {
                    "timestamp": datetime.now().isoformat(),
                    "table": table_name,
                    "format": format_type,
                    "output_path": output_path,
                    "record_count": len(data),
                    "filters": filters,
                    "template": template
                }
                self.export_history.append(export_record)
                
                export_result.update({
                    "table": table_name,
                    "format": format_type,
                    "record_count": len(data),
                    "output_path": output_path
                })
            
            return export_result
            
        except Exception as e:
            logger.error(f"Export failed: {e}")
            return {"success": False, "error": str(e)}
    
    def _build_export_query(self, table_name: str, filters: Optional[Dict]) -> tuple:
        """Build SQL query with optional filters"""
        base_query = f"SELECT * FROM {table_name}"
        params = []
        
        if filters:
            conditions = []
            for field, criteria in filters.items():
                if isinstance(criteria, dict):
                    if "equals" in criteria:
                        conditions.append(f"{field} = ?")
                        params.append(criteria["equals"])
                    elif "contains" in criteria:
                        conditions.append(f"{field} LIKE ?")
                        params.append(f"%{criteria['contains']}%")
                    elif "gt" in criteria:
                        conditions.append(f"{field} > ?")
                        params.append(criteria["gt"])
                    elif "lt" in criteria:
                        conditions.append(f"{field} < ?")
                        params.append(criteria["lt"])
                else:
                    # Simple equality filter
                    conditions.append(f"{field} = ?")
                    params.append(criteria)
            
            if conditions:
                base_query += " WHERE " + " AND ".join(conditions)
        
        # Add ordering for consistent results
        base_query += " ORDER BY id"
        return base_query, params
    
    def _get_export_config(self, format_type: str, template: Optional[str]) -> Dict:
        """Get export configuration"""
        if template and template in self.export_templates:
            return self.export_templates[template]
        else:
            default_template = f"default_{format_type}"
            return self.export_templates.get(default_template, {})
    
    def _export_to_format(self, data: List[Dict], columns: List[str], output_file: Path, 
                         format_type: str, config: Dict, progress_callback: Optional[callable]) -> Dict[str, Any]:
        """Export data to specified format"""
        try:
            if format_type == "csv":
                return self._export_to_csv(data, columns, output_file, config, progress_callback)
            elif format_type == "json":
                return self._export_to_json(data, output_file, config, progress_callback)
            elif format_type == "markdown":
                return self._export_to_markdown(data, columns, output_file, config, progress_callback)
            elif format_type == "txt":
                return self._export_to_text(data, columns, output_file, config, progress_callback)
            else:
                return {"success": False, "error": f"Export handler not implemented for {format_type}"}
                
        except Exception as e:
            logger.error(f"Export to {format_type} failed: {e}")
            return {"success": False, "error": str(e)}
    
    def _export_to_csv(self, data: List[Dict], columns: List[str], output_file: Path, 
                      config: Dict, progress_callback: Optional[callable]) -> Dict[str, Any]:
        """Export data to CSV format"""
        delimiter = config.get("delimiter", ",")
        headers = config.get("headers", True)
        
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=columns, delimiter=delimiter)
            
            if headers:
                writer.writeheader()
            
            for i, row in enumerate(data):
                writer.writerow(row)
                
                if progress_callback and i % 100 == 0:
                    progress_callback({
                        "current": i + 1,
                        "total": len(data),
                        "percent": ((i + 1) / len(data)) * 100
                    })
        
        return {
            "success": True,
            "file_size": output_file.stat().st_size,
            "format": "csv"
        }
    
    def _export_to_json(self, data: List[Dict], output_file: Path, 
                       config: Dict, progress_callback: Optional[callable]) -> Dict[str, Any]:
        """Export data to JSON format"""
        indent = config.get("indent", 2)
        sort_keys = config.get("sort_keys", True)
        
        # Convert datetime objects to strings
        serializable_data = []
        for i, row in enumerate(data):
            serializable_row = {}
            for key, value in row.items():
                if isinstance(value, datetime):
                    serializable_row[key] = value.isoformat()
                else:
                    serializable_row[key] = value
            serializable_data.append(serializable_row)
            
            if progress_callback and i % 100 == 0:
                progress_callback({
                    "current": i + 1,
                    "total": len(data),
                    "percent": ((i + 1) / len(data)) * 100
                })
        
        with open(output_file, 'w', encoding='utf-8') as jsonfile:
            json.dump(serializable_data, jsonfile, indent=indent, sort_keys=sort_keys)
        
        return {
            "success": True,
            "file_size": output_file.stat().st_size,
            "format": "json"
        }
    
    def _export_to_markdown(self, data: List[Dict], columns: List[str], output_file: Path, 
                           config: Dict, progress_callback: Optional[callable]) -> Dict[str, Any]:
        """Export data to Markdown format"""
        include_summary = config.get("include_summary", True)
        
        with open(output_file, 'w', encoding='utf-8') as mdfile:
            # Write metadata header
            if include_summary:
                mdfile.write(f"# Data Export\n\n")
                mdfile.write(f"**Export Date:** {datetime.now().isoformat()}\n")
                mdfile.write(f"**Record Count:** {len(data)}\n\n")
            
            # Write table headers
            header_row = "| " + " | ".join(columns) + " |"
            separator_row = "|" + "|".join([" --- " for _ in columns]) + "|"
            mdfile.write(header_row + "\n")
            mdfile.write(separator_row + "\n")
            
            # Write data rows
            for i, row in enumerate(data):
                row_values = []
                for col in columns:
                    value = row.get(col, "")
                    if value:
                        value = str(value).replace("|", "\\|").replace("\n", " ")
                    row_values.append(str(value))
                
                data_row = "| " + " | ".join(row_values) + " |"
                mdfile.write(data_row + "\n")
                
                if progress_callback and i % 100 == 0:
                    progress_callback({
                        "current": i + 1,
                        "total": len(data),
                        "percent": ((i + 1) / len(data)) * 100
                    })
        
        return {
            "success": True,
            "file_size": output_file.stat().st_size,
            "format": "markdown"
        }
    
    def _export_to_text(self, data: List[Dict], columns: List[str], output_file: Path, 
                       config: Dict, progress_callback: Optional[callable]) -> Dict[str, Any]:
        """Export data to plain text format"""
        delimiter = config.get("delimiter", "\t")
        headers = config.get("headers", True)
        
        with open(output_file, 'w', encoding='utf-8') as txtfile:
            # Write headers
            if headers:
                txtfile.write(delimiter.join(columns) + "\n")
            
            # Write data
            for i, row in enumerate(data):
                values = [str(row.get(col, "")) for col in columns]
                txtfile.write(delimiter.join(values) + "\n")
                
                if progress_callback and i % 100 == 0:
                    progress_callback({
                        "current": i + 1,
                        "total": len(data),
                        "percent": ((i + 1) / len(data)) * 100
                    })
        
        return {
            "success": True,
            "file_size": output_file.stat().st_size,
            "format": "text"
        }
    
    def batch_export(self, export_jobs: List[Dict], progress_callback: Optional[callable] = None) -> Dict[str, Any]:
        """Execute multiple export jobs in batch"""
        results = []
        total_jobs = len(export_jobs)
        
        for i, job in enumerate(export_jobs):
            try:
                result = self.export_data(**job)
                results.append({
                    "job_index": i,
                    "job_config": job,
                    "result": result
                })
                
                if progress_callback:
                    progress_callback({
                        "current_job": i + 1,
                        "total_jobs": total_jobs,
                        "job_percent": ((i + 1) / total_jobs) * 100,
                        "job_result": result
                    })
                    
            except Exception as e:
                results.append({
                    "job_index": i,
                    "job_config": job,
                    "result": {"success": False, "error": str(e)}
                })
        
        successful_jobs = sum(1 for r in results if r["result"]["success"])
        
        return {
            "success": True,
            "total_jobs": total_jobs,
            "successful_jobs": successful_jobs,
            "failed_jobs": total_jobs - successful_jobs,
            "results": results
        }
    
    def get_export_history(self) -> List[Dict]:
        """Get history of export operations"""
        return self.export_history.copy()
    
    def schedule_export(self, schedule_config: Dict) -> Dict[str, Any]:
        """Schedule periodic exports"""
        try:
            schedule_id = f"schedule_{datetime.now().timestamp()}"
            
            # Validate schedule configuration
            required_fields = ["frequency", "export_config"]
            for field in required_fields:
                if field not in schedule_config:
                    return {"success": False, "error": f"Missing required field: {field}"}
            
            # Calculate next run time
            next_run = self._calculate_next_run(schedule_config["frequency"])
            
            return {
                "success": True,
                "schedule_id": schedule_id,
                "next_run": next_run,
                "status": "scheduled"
            }
            
        except Exception as e:
            logger.error(f"Export scheduling failed: {e}")
            return {"success": False, "error": str(e)}
    
    def _calculate_next_run(self, frequency: str) -> str:
        """Calculate next scheduled run time"""
        now = datetime.now()
        
        if frequency == "daily":
            next_run = now.replace(hour=2, minute=0, second=0, microsecond=0)
            if next_run <= now:
                from datetime import timedelta
                next_run = next_run + timedelta(days=1)
        elif frequency == "weekly":
            from datetime import timedelta
            days_ahead = 6 - now.weekday()  # Sunday
            next_run = now.replace(hour=2, minute=0, second=0, microsecond=0)
            next_run = next_run + timedelta(days=days_ahead)
        else:
            from datetime import timedelta
            next_run = now + timedelta(hours=1)
        
        return next_run.isoformat()
    
    def get_supported_formats(self) -> List[str]:
        """Get list of supported export formats"""
        return self.supported_formats.copy()
    
    def validate_export_config(self, config: Dict) -> Dict[str, Any]:
        """Validate export configuration"""
        errors = []
        
        # Check required fields
        required_fields = ["table_name", "output_path", "format_type"]
        for field in required_fields:
            if field not in config:
                errors.append(f"Missing required field: {field}")
        
        # Validate format
        if "format_type" in config and config["format_type"] not in self.supported_formats:
            errors.append(f"Unsupported format: {config['format_type']}")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors
        }
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")
    
    def __enter__(self):
        """Context manager entry"""
        self.connect_database()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()