#!/usr/bin/env python3
"""
DF-08 Module - Standard Interface Implementation
Phoenix Memory System - Search Engine
"""

import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from df_08 import SearchEngine

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Module:
    """Standard interface for DF-08 Search Engine Module"""

    def __init__(self, config_path=None):
        """Initialize module with optional config"""
        self.name = "DF-08"
        self.version = "1.0.0"
        self.status = "initialized"
        self.search_engine = None
        self.config = self._load_config(config_path) if config_path else {}

        # Initialize search engine
        db_path = self.config.get('db_path', 'phoenix_memory.db')

        try:
            self.search_engine = SearchEngine(db_path=db_path)
            self.status = "ready"
            logger.info(f"Module {self.name} initialized successfully")
        except Exception as e:
            self.status = "error"
            logger.error(f"Module {self.name} initialization failed: {e}")
            raise

    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from file"""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Failed to load config from {config_path}: {e}")
            return {}

    def health_check(self):
        """Return module health status"""
        try:
            if self.search_engine:
                # Test database connection
                if self.search_engine.connect_database():
                    return {
                        "status": "healthy",
                        "module": self.name,
                        "version": self.version,
                        "database_status": "connected",
                        "search_index_status": "ready"
                    }
                else:
                    return {
                        "status": "unhealthy",
                        "module": self.name,
                        "version": self.version,
                        "error": "Database connection failed"
                    }
            else:
                return {
                    "status": "unhealthy",
                    "module": self.name,
                    "version": self.version,
                    "error": "Search engine not initialized"
                }
        except Exception as e:
            return {
                "status": "unhealthy",
                "module": self.name,
                "version": self.version,
                "error": str(e)
            }

    def process(self, input_data):
        """Main processing function - Search operations"""
        try:
            operation = input_data.get('operation')
            params = input_data.get('params', {})

            if operation == 'search':
                query = params.get('query')
                if not query:
                    return {"status": "error", "message": "query parameter required"}

                table_name = params.get('table_name')
                search_fields = params.get('search_fields')
                search_type = params.get('search_type', 'full_text')
                limit = params.get('limit', 10)
                
                result = self.search_engine.search(
                    query=query,
                    table_name=table_name,
                    search_fields=search_fields,
                    search_type=search_type,
                    limit=limit
                )
                return {"result": result, "status": "success", "operation": operation}

            elif operation == 'fuzzy_search':
                query = params.get('query')
                if not query:
                    return {"status": "error", "message": "query parameter required"}

                table_name = params.get('table_name')
                search_fields = params.get('search_fields')
                similarity_threshold = params.get('similarity_threshold', 0.6)
                
                result = self.search_engine.fuzzy_search(
                    query=query,
                    table_name=table_name,
                    search_fields=search_fields,
                    similarity_threshold=similarity_threshold
                )
                return {"result": result, "status": "success", "operation": operation}

            elif operation == 'semantic_search':
                query = params.get('query')
                if not query:
                    return {"status": "error", "message": "query parameter required"}

                table_name = params.get('table_name')
                search_fields = params.get('search_fields')
                limit = params.get('limit', 10)
                
                result = self.search_engine.semantic_search(
                    query=query,
                    table_name=table_name,
                    search_fields=search_fields,
                    limit=limit
                )
                return {"result": result, "status": "success", "operation": operation}

            elif operation == 'build_search_index':
                table_name = params.get('table_name')
                search_fields = params.get('search_fields')
                
                result = self.search_engine.build_search_index(
                    table_name=table_name,
                    search_fields=search_fields
                )
                return {"result": result, "status": "success", "operation": operation}

            elif operation == 'get_search_suggestions':
                query = params.get('query')
                table_name = params.get('table_name')
                limit = params.get('limit', 5)
                
                result = self.search_engine.get_search_suggestions(
                    query=query,
                    table_name=table_name,
                    limit=limit
                )
                return {"result": result, "status": "success", "operation": operation}

            elif operation == 'get_search_history':
                result = self.search_engine.get_search_history()
                return {"result": result, "status": "success", "operation": operation}

            else:
                return {
                    "status": "error",
                    "message": f"Unknown operation: {operation}",
                    "available_operations": [
                        "search",
                        "fuzzy_search",
                        "semantic_search",
                        "build_search_index",
                        "get_search_suggestions",
                        "get_search_history"
                    ]
                }

        except Exception as e:
            logger.error(f"Processing failed: {e}")
            return {
                "status": "error",
                "message": str(e),
                "timestamp": datetime.now().isoformat()
            }

    def get_schema(self):
        """Return input/output schema"""
        return {
            "input": {
                "type": "object",
                "required": ["operation"],
                "properties": {
                    "operation": {
                        "type": "string",
                        "enum": [
                            "search",
                            "fuzzy_search",
                            "semantic_search",
                            "build_search_index",
                            "get_search_suggestions",
                            "get_search_history"
                        ],
                        "description": "The search operation to perform"
                    },
                    "params": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Search query text"
                            },
                            "table_name": {
                                "type": "string",
                                "description": "Name of the table to search"
                            },
                            "search_fields": {
                                "type": "array",
                                "description": "List of fields to search in"
                            },
                            "search_type": {
                                "type": "string",
                                "enum": ["full_text", "exact", "partial"],
                                "description": "Type of search to perform"
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Maximum number of results to return"
                            },
                            "similarity_threshold": {
                                "type": "number",
                                "description": "Minimum similarity threshold for fuzzy search"
                            }
                        }
                    }
                }
            },
            "output": {
                "type": "object",
                "properties": {
                    "status": {"type": "string"},
                    "result": {"type": "object"},
                    "operation": {"type": "string"},
                    "timestamp": {"type": "string"}
                }
            }
        }

    def test(self):
        """Run self-tests"""
        from .test_df_08 import run_all_tests
        return run_all_tests()

    def close(self):
        """Close module resources"""
        if self.search_engine:
            self.search_engine.close()
            logger.info(f"Module {self.name} closed")

    def __enter__(self):
        """Context manager entry"""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()

