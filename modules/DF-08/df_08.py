#!/usr/bin/env python3
"""
DF-08 Core Implementation - Search Engine
Phoenix Memory System - Data Foundation Layer

Full-text search across all data with fuzzy matching, semantic search, and ranking.
"""

import re
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
import sqlite3
import uuid
import difflib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SearchEngine:
    """Core Search Engine for Phoenix Memory System"""

    def __init__(self, db_path: str = "search_engine.db"):
        self.db_path = db_path
        self.connection = None
        self.cursor = None
        self._initialize_database()
        logger.info(f"SearchEngine initialized at {db_path}")

    def _initialize_database(self):
        """Initialize SQLite database with FTS support"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.cursor = self.connection.cursor()
            
            # Create main documents table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS documents (
                    doc_id TEXT PRIMARY KEY,
                    title TEXT,
                    content TEXT NOT NULL,
                    doc_type TEXT,
                    source TEXT,
                    metadata TEXT,
                    created_date TEXT NOT NULL,
                    modified_date TEXT NOT NULL
                )
            ''')
            
            # Create FTS virtual table for full-text search
            self.cursor.execute('''
                CREATE VIRTUAL TABLE IF NOT EXISTS documents_fts USING fts5(
                    doc_id, title, content, doc_type, source,
                    content='documents', content_rowid='rowid'
                )
            ''')
            
            # Create search history table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS search_history (
                    search_id TEXT PRIMARY KEY,
                    query TEXT NOT NULL,
                    search_type TEXT NOT NULL,
                    result_count INTEGER DEFAULT 0,
                    search_date TEXT NOT NULL,
                    filters TEXT,
                    execution_time REAL
                )
            ''')
            
            # Create triggers to keep FTS in sync
            self.cursor.execute('''
                CREATE TRIGGER IF NOT EXISTS documents_ai AFTER INSERT ON documents BEGIN
                  INSERT INTO documents_fts(rowid, doc_id, title, content, doc_type, source)
                  VALUES (new.rowid, new.doc_id, new.title, new.content, new.doc_type, new.source);
                END
            ''')
            
            self.cursor.execute('''
                CREATE TRIGGER IF NOT EXISTS documents_ad AFTER DELETE ON documents BEGIN
                  INSERT INTO documents_fts(documents_fts, rowid, doc_id, title, content, doc_type, source)
                  VALUES('delete', old.rowid, old.doc_id, old.title, old.content, old.doc_type, old.source);
                END
            ''')
            
            self.connection.commit()
            logger.info("Database initialized successfully")
            
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            raise

    def index_document(self, doc_id: str, title: str, content: str, 
                      doc_type: str = "document", source: str = "unknown",
                      metadata: Dict = None) -> Dict[str, Any]:
        """Index a document for searching"""
        created_date = datetime.now().isoformat()
        
        try:
            self.cursor.execute('''
                INSERT OR REPLACE INTO documents 
                (doc_id, title, content, doc_type, source, metadata, created_date, modified_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (doc_id, title, content, doc_type, source, 
                  str(metadata) if metadata else None, created_date, created_date))
            
            self.connection.commit()
            logger.info(f"Indexed document: {doc_id}")
            
            return {
                "status": "success",
                "doc_id": doc_id,
                "indexed_date": created_date
            }
            
        except Exception as e:
            logger.error(f"Failed to index document {doc_id}: {e}")
            raise

    def search(self, query: str, search_type: str = "fulltext", 
               filters: Dict = None, limit: int = 50) -> Dict[str, Any]:
        """Perform search with various methods"""
        search_id = str(uuid.uuid4())
        search_date = datetime.now().isoformat()
        start_time = datetime.now()
        
        try:
            if search_type == "fulltext":
                results = self._fulltext_search(query, filters, limit)
            elif search_type == "fuzzy":
                results = self._fuzzy_search(query, filters, limit)
            elif search_type == "semantic":
                results = self._semantic_search(query, filters, limit)
            elif search_type == "exact":
                results = self._exact_search(query, filters, limit)
            elif search_type == "regex":
                results = self._regex_search(query, filters, limit)
            else:
                raise ValueError(f"Unsupported search type: {search_type}")
            
            # Calculate execution time
            end_time = datetime.now()
            execution_time = (end_time - start_time).total_seconds()
            
            # Log search to history
            self.cursor.execute('''
                INSERT INTO search_history 
                (search_id, query, search_type, result_count, search_date, 
                 filters, execution_time)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (search_id, query, search_type, len(results), search_date,
                  str(filters) if filters else None, execution_time))
            
            self.connection.commit()
            
            return {
                "search_id": search_id,
                "query": query,
                "search_type": search_type,
                "result_count": len(results),
                "execution_time": execution_time,
                "results": results,
                "search_date": search_date
            }
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise

    def _fulltext_search(self, query: str, filters: Dict = None, limit: int = 50) -> List[Dict]:
        """Full-text search using FTS5"""
        try:
            # Prepare FTS query
            fts_query = self._prepare_fts_query(query)
            
            sql = '''
                SELECT d.doc_id, d.title, d.content, d.doc_type, d.source, 
                       d.created_date, rank
                FROM documents_fts fts
                JOIN documents d ON d.rowid = fts.rowid
                WHERE documents_fts MATCH ?
            '''
            params = [fts_query]
            
            # Apply filters
            if filters:
                sql, params = self._apply_search_filters(sql, params, filters)
            
            sql += ' ORDER BY rank LIMIT ?'
            params.append(limit)
            
            self.cursor.execute(sql, params)
            
            results = []
            for row in self.cursor.fetchall():
                doc_id, title, content, doc_type, source, created_date, rank = row
                results.append({
                    "doc_id": doc_id,
                    "title": title,
                    "content": content[:500] + "..." if len(content) > 500 else content,
                    "doc_type": doc_type,
                    "source": source,
                    "created_date": created_date,
                    "relevance_score": rank,
                    "highlights": self._extract_highlights(content, query)
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Full-text search failed: {e}")
            return []

    def _fuzzy_search(self, query: str, filters: Dict = None, limit: int = 50) -> List[Dict]:
        """Fuzzy search using similarity matching"""
        try:
            # Get all documents
            sql = '''
                SELECT doc_id, title, content, doc_type, source, created_date
                FROM documents
            '''
            params = []
            
            if filters:
                sql, params = self._apply_search_filters(sql, params, filters)
            
            self.cursor.execute(sql, params)
            
            results = []
            query_lower = query.lower()
            
            for row in self.cursor.fetchall():
                doc_id, title, content, doc_type, source, created_date = row
                
                # Calculate similarity scores
                title_score = difflib.SequenceMatcher(None, query_lower, title.lower()).ratio()
                content_score = difflib.SequenceMatcher(None, query_lower, content.lower()).ratio()
                
                # Combined score with title weighted higher
                combined_score = (title_score * 0.7) + (content_score * 0.3)
                
                # Only include results above threshold
                if combined_score > 0.1:
                    results.append({
                        "doc_id": doc_id,
                        "title": title,
                        "content": content[:500] + "..." if len(content) > 500 else content,
                        "doc_type": doc_type,
                        "source": source,
                        "created_date": created_date,
                        "relevance_score": combined_score,
                        "fuzzy_match": True
                    })
            
            # Sort by relevance score
            results.sort(key=lambda x: x['relevance_score'], reverse=True)
            
            return results[:limit]
            
        except Exception as e:
            logger.error(f"Fuzzy search failed: {e}")
            return []

    def _semantic_search(self, query: str, filters: Dict = None, limit: int = 50) -> List[Dict]:
        """Semantic search using keyword expansion and context"""
        try:
            # Expand query with synonyms and related terms
            expanded_query = self._expand_query_semantically(query)
            
            # Use expanded query for FTS search
            return self._fulltext_search(expanded_query, filters, limit)
            
        except Exception as e:
            logger.error(f"Semantic search failed: {e}")
            return []

    def _exact_search(self, query: str, filters: Dict = None, limit: int = 50) -> List[Dict]:
        """Exact phrase search"""
        try:
            sql = '''
                SELECT doc_id, title, content, doc_type, source, created_date
                FROM documents 
                WHERE content LIKE ?
            '''
            params = [f'%{query}%']
            
            if filters:
                sql, params = self._apply_search_filters(sql, params, filters)
            
            sql += ' LIMIT ?'
            params.append(limit)
            
            self.cursor.execute(sql, params)
            
            results = []
            for row in self.cursor.fetchall():
                doc_id, title, content, doc_type, source, created_date = row
                results.append({
                    "doc_id": doc_id,
                    "title": title,
                    "content": content[:500] + "..." if len(content) > 500 else content,
                    "doc_type": doc_type,
                    "source": source,
                    "created_date": created_date,
                    "relevance_score": 1.0,
                    "exact_match": True,
                    "highlights": self._extract_highlights(content, query)
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Exact search failed: {e}")
            return []

    def _regex_search(self, pattern: str, filters: Dict = None, limit: int = 50) -> List[Dict]:
        """Regular expression search"""
        try:
            # Compile regex pattern
            regex = re.compile(pattern, re.IGNORECASE)
            
            sql = '''
                SELECT doc_id, title, content, doc_type, source, created_date
                FROM documents
            '''
            params = []
            
            if filters:
                sql, params = self._apply_search_filters(sql, params, filters)
            
            self.cursor.execute(sql, params)
            
            results = []
            for row in self.cursor.fetchall():
                doc_id, title, content, doc_type, source, created_date = row
                
                # Check if regex matches
                if regex.search(content) or regex.search(title):
                    results.append({
                        "doc_id": doc_id,
                        "title": title,
                        "content": content[:500] + "..." if len(content) > 500 else content,
                        "doc_type": doc_type,
                        "source": source,
                        "created_date": created_date,
                        "relevance_score": 1.0,
                        "regex_match": True,
                        "matches": regex.findall(content)[:10]  # First 10 matches
                    })
                    
                    if len(results) >= limit:
                        break
            
            return results
            
        except Exception as e:
            logger.error(f"Regex search failed: {e}")
            return []

    def _prepare_fts_query(self, query: str) -> str:
        """Prepare query for FTS5"""
        # Simple preparation - can be enhanced
        terms = query.split()
        # Escape special FTS5 characters
        escaped_terms = []
        for term in terms:
            escaped_term = re.sub(r'[^\w\s]', '', term)
            if escaped_term:
                escaped_terms.append(f'"{escaped_term}"')
        
        return ' AND '.join(escaped_terms) if escaped_terms else query

    def _expand_query_semantically(self, query: str) -> str:
        """Expand query with semantic terms"""
        # Simple semantic expansion - can be enhanced with NLP
        expansions = {
            'python': ['python', 'programming', 'code', 'script'],
            'machine learning': ['ml', 'ai', 'artificial intelligence', 'neural network'],
            'database': ['db', 'sql', 'data', 'table'],
            'web': ['website', 'html', 'css', 'javascript', 'browser']
        }
        
        query_lower = query.lower()
        expanded_terms = [query]
        
        for key, synonyms in expansions.items():
            if key in query_lower:
                expanded_terms.extend(synonyms)
        
        return ' OR '.join(f'"{term}"' for term in expanded_terms)

    def _apply_search_filters(self, sql: str, params: List, filters: Dict) -> Tuple[str, List]:
        """Apply filters to search query"""
        if 'doc_type' in filters:
            sql += ' AND doc_type = ?'
            params.append(filters['doc_type'])
        
        if 'source' in filters:
            sql += ' AND source = ?'
            params.append(filters['source'])
        
        if 'date_from' in filters:
            sql += ' AND created_date >= ?'
            params.append(filters['date_from'])
        
        if 'date_to' in filters:
            sql += ' AND created_date <= ?'
            params.append(filters['date_to'])
        
        return sql, params

    def _extract_highlights(self, content: str, query: str, context_chars: int = 100) -> List[str]:
        """Extract highlighted snippets from content"""
        highlights = []
        query_terms = query.lower().split()
        content_lower = content.lower()
        
        for term in query_terms:
            start = 0
            while True:
                pos = content_lower.find(term, start)
                if pos == -1:
                    break
                
                # Extract context around the match
                start_pos = max(0, pos - context_chars)
                end_pos = min(len(content), pos + len(term) + context_chars)
                
                snippet = content[start_pos:end_pos]
                # Highlight the term
                highlighted = snippet.replace(
                    content[pos:pos+len(term)], 
                    f"**{content[pos:pos+len(term)]}**"
                )
                
                highlights.append(highlighted)
                start = pos + 1
                
                if len(highlights) >= 3:  # Limit highlights
                    break
        
        return highlights[:3]

    def get_search_suggestions(self, partial_query: str, limit: int = 10) -> List[str]:
        """Get search suggestions based on partial query"""
        try:
            # Get suggestions from document titles and content
            self.cursor.execute('''
                SELECT DISTINCT title FROM documents 
                WHERE title LIKE ? 
                ORDER BY title 
                LIMIT ?
            ''', (f'%{partial_query}%', limit))
            
            suggestions = [row[0] for row in self.cursor.fetchall()]
            
            # Add suggestions from search history
            self.cursor.execute('''
                SELECT DISTINCT query FROM search_history 
                WHERE query LIKE ? 
                ORDER BY search_date DESC 
                LIMIT ?
            ''', (f'%{partial_query}%', limit - len(suggestions)))
            
            suggestions.extend([row[0] for row in self.cursor.fetchall()])
            
            return list(set(suggestions))[:limit]  # Remove duplicates
            
        except Exception as e:
            logger.error(f"Error getting suggestions: {e}")
            return []

    def get_search_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get search history"""
        try:
            self.cursor.execute('''
                SELECT search_id, query, search_type, result_count, 
                       search_date, execution_time
                FROM search_history 
                ORDER BY search_date DESC 
                LIMIT ?
            ''', (limit,))
            
            history = []
            for row in self.cursor.fetchall():
                search_id, query, search_type, result_count, search_date, execution_time = row
                history.append({
                    "search_id": search_id,
                    "query": query,
                    "search_type": search_type,
                    "result_count": result_count,
                    "search_date": search_date,
                    "execution_time": execution_time
                })
            
            return history
            
        except Exception as e:
            logger.error(f"Error getting search history: {e}")
            return []

    def get_statistics(self) -> Dict[str, Any]:
        """Get search engine statistics"""
        try:
            # Document statistics
            self.cursor.execute('SELECT COUNT(*) FROM documents')
            total_docs = self.cursor.fetchone()[0]
            
            self.cursor.execute('SELECT COUNT(DISTINCT doc_type) FROM documents')
            doc_types = self.cursor.fetchone()[0]
            
            # Search statistics
            self.cursor.execute('SELECT COUNT(*) FROM search_history')
            total_searches = self.cursor.fetchone()[0]
            
            self.cursor.execute('SELECT AVG(execution_time) FROM search_history')
            avg_execution_time = self.cursor.fetchone()[0] or 0
            
            return {
                "total_documents": total_docs,
                "document_types": doc_types,
                "total_searches": total_searches,
                "average_execution_time": avg_execution_time
            }
            
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {}

    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")


def generate_test_data():
    """Generate test search data"""
    return [
        {
            "doc_id": "doc_1",
            "title": "Python Programming Guide",
            "content": "Python is a powerful programming language used for web development, data science, and machine learning.",
            "doc_type": "guide",
            "source": "documentation"
        },
        {
            "doc_id": "doc_2",
            "title": "Machine Learning Basics",
            "content": "Machine learning is a subset of artificial intelligence that focuses on algorithms that can learn from data.",
            "doc_type": "tutorial",
            "source": "education"
        }
    ]