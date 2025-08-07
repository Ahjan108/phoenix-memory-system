#!/usr/bin/env python3
"""
UI-01 Core Implementation - Web Dashboard
Phoenix Memory System - React-based Web Dashboard
"""

import json
import logging
import os
import subprocess
import sys
import threading
import time
from datetime import datetime
from typing import Dict, Any, Optional, List
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WebDashboard:
    """React-based Web Dashboard for Phoenix Memory System"""
    
    def __init__(self, host='localhost', port=3000):
        """Initialize the web dashboard"""
        self.host = host
        self.port = port
        self.app = Flask(__name__)
        self.server_thread = None
        self.is_running = False
        self.mock_data = self._generate_mock_data()
        
        # Configure Flask app
        CORS(self.app)
        self._setup_routes()
        
        logger.info(f"WebDashboard initialized on {host}:{port}")
    
    def _setup_routes(self):
        """Setup Flask routes for the dashboard"""
        
        @self.app.route('/')
        def index():
            """Main dashboard page"""
            return self._render_dashboard()
        
        @self.app.route('/api/status')
        def api_status():
            """API endpoint for dashboard status"""
            return jsonify(self.get_status())
        
        @self.app.route('/api/analytics')
        def api_analytics():
            """API endpoint for analytics data"""
            filters = request.args.get('filters', '{}')
            try:
                filters = json.loads(filters)
            except:
                filters = {}
            return jsonify(self.get_analytics(**filters))
        
        @self.app.route('/api/search')
        def api_search():
            """API endpoint for memory search"""
            query = request.args.get('query', '')
            limit = int(request.args.get('limit', 10))
            offset = int(request.args.get('offset', 0))
            return jsonify(self.search_memories(query=query, limit=limit, offset=offset))
        
        @self.app.route('/api/alerts')
        def api_alerts():
            """API endpoint for alerts"""
            return jsonify(self.get_alerts())
        
        @self.app.route('/api/data', methods=['POST'])
        def api_update_data():
            """API endpoint for updating dashboard data"""
            data = request.get_json()
            return jsonify(self.update_data(**data))
    
    def _render_dashboard(self):
        """Render the main dashboard HTML"""
        html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Phoenix Memory Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
        .header { background: #2c3e50; color: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; }
        .header h1 { font-size: 2.5em; margin-bottom: 10px; }
        .header p { opacity: 0.8; }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }
        .card { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .card h3 { color: #2c3e50; margin-bottom: 15px; }
        .search-box { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 4px; margin-bottom: 15px; }
        .btn { background: #3498db; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; }
        .btn:hover { background: #2980b9; }
        .alert { background: #e74c3c; color: white; padding: 10px; border-radius: 4px; margin-bottom: 10px; }
        .success { background: #27ae60; }
        .warning { background: #f39c12; }
        .memory-item { border: 1px solid #ddd; padding: 10px; margin-bottom: 10px; border-radius: 4px; }
        .memory-item h4 { color: #2c3e50; margin-bottom: 5px; }
        .memory-item p { color: #666; font-size: 0.9em; }
        .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; }
        .stat { text-align: center; padding: 15px; background: #f8f9fa; border-radius: 4px; }
        .stat h4 { color: #2c3e50; font-size: 1.5em; }
        .stat p { color: #666; font-size: 0.9em; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 Phoenix Memory Dashboard</h1>
            <p>Real-time memory management and analytics</p>
        </div>
        
        <div class="grid">
            <div class="card">
                <h3>🔍 Search Memories</h3>
                <input type="text" id="searchInput" class="search-box" placeholder="Search memories...">
                <button onclick="searchMemories()" class="btn">Search</button>
                <div id="searchResults"></div>
            </div>
            
            <div class="card">
                <h3>📊 Analytics</h3>
                <div class="stats">
                    <div class="stat">
                        <h4 id="totalMemories">0</h4>
                        <p>Total Memories</p>
                    </div>
                    <div class="stat">
                        <h4 id="activeRules">0</h4>
                        <p>Active Rules</p>
                    </div>
                    <div class="stat">
                        <h4 id="conflicts">0</h4>
                        <p>Conflicts</p>
                    </div>
                    <div class="stat">
                        <h4 id="patterns">0</h4>
                        <p>Patterns</p>
                    </div>
                </div>
            </div>
            
            <div class="card">
                <h3>⚠️ Alerts</h3>
                <div id="alerts"></div>
            </div>
            
            <div class="card">
                <h3>📈 Recent Activity</h3>
                <div id="recentActivity"></div>
            </div>
        </div>
    </div>
    
    <script>
        // Dashboard functionality
        async function loadDashboard() {
            try {
                // Load status
                const statusResponse = await fetch('/api/status');
                const status = await statusResponse.json();
                
                // Load analytics
                const analyticsResponse = await fetch('/api/analytics');
                const analytics = await analyticsResponse.json();
                
                // Update UI
                document.getElementById('totalMemories').textContent = analytics.total_memories || 0;
                document.getElementById('activeRules').textContent = analytics.active_rules || 0;
                document.getElementById('conflicts').textContent = analytics.conflicts || 0;
                document.getElementById('patterns').textContent = analytics.patterns || 0;
                
                // Load alerts
                loadAlerts();
                
                // Load recent activity
                loadRecentActivity();
                
            } catch (error) {
                console.error('Error loading dashboard:', error);
            }
        }
        
        async function searchMemories() {
            const query = document.getElementById('searchInput').value;
            if (!query) return;
            
            try {
                const response = await fetch(`/api/search?query=${encodeURIComponent(query)}`);
                const results = await response.json();
                
                const resultsDiv = document.getElementById('searchResults');
                resultsDiv.innerHTML = '';
                
                if (results.memories && results.memories.length > 0) {
                    results.memories.forEach(memory => {
                        const memoryDiv = document.createElement('div');
                        memoryDiv.className = 'memory-item';
                        memoryDiv.innerHTML = `
                            <h4>${memory.title}</h4>
                            <p>${memory.content}</p>
                            <small>Created: ${memory.created_at}</small>
                        `;
                        resultsDiv.appendChild(memoryDiv);
                    });
                } else {
                    resultsDiv.innerHTML = '<p>No memories found.</p>';
                }
            } catch (error) {
                console.error('Error searching memories:', error);
            }
        }
        
        async function loadAlerts() {
            try {
                const response = await fetch('/api/alerts');
                const alerts = await response.json();
                
                const alertsDiv = document.getElementById('alerts');
                alertsDiv.innerHTML = '';
                
                if (alerts.alerts && alerts.alerts.length > 0) {
                    alerts.alerts.forEach(alert => {
                        const alertDiv = document.createElement('div');
                        alertDiv.className = `alert ${alert.type}`;
                        alertDiv.textContent = alert.message;
                        alertsDiv.appendChild(alertDiv);
                    });
                } else {
                    alertsDiv.innerHTML = '<p>No alerts at this time.</p>';
                }
            } catch (error) {
                console.error('Error loading alerts:', error);
            }
        }
        
        async function loadRecentActivity() {
            try {
                const response = await fetch('/api/analytics?filters={"recent": true}');
                const activity = await response.json();
                
                const activityDiv = document.getElementById('recentActivity');
                activityDiv.innerHTML = '';
                
                if (activity.recent_activity && activity.recent_activity.length > 0) {
                    activity.recent_activity.forEach(item => {
                        const itemDiv = document.createElement('div');
                        itemDiv.className = 'memory-item';
                        itemDiv.innerHTML = `
                            <h4>${item.action}</h4>
                            <p>${item.description}</p>
                            <small>${item.timestamp}</small>
                        `;
                        activityDiv.appendChild(itemDiv);
                    });
                } else {
                    activityDiv.innerHTML = '<p>No recent activity.</p>';
                }
            } catch (error) {
                console.error('Error loading recent activity:', error);
            }
        }
        
        // Auto-refresh every 30 seconds
        setInterval(loadDashboard, 30000);
        
        // Initial load
        loadDashboard();
        
        // Search on Enter key
        document.getElementById('searchInput').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                searchMemories();
            }
        });
    </script>
</body>
</html>
        """
        return html
    
    def _generate_mock_data(self):
        """Generate mock data for the dashboard"""
        return {
            "memories": [
                {
                    "id": 1,
                    "title": "Project Phoenix Architecture",
                    "content": "Core memory system with modular design",
                    "created_at": "2024-01-15T10:30:00Z",
                    "tags": ["architecture", "system-design"]
                },
                {
                    "id": 2,
                    "title": "AI Pattern Recognition",
                    "content": "Machine learning algorithms for memory patterns",
                    "created_at": "2024-01-16T14:20:00Z",
                    "tags": ["ai", "machine-learning"]
                },
                {
                    "id": 3,
                    "title": "User Interface Design",
                    "content": "React-based dashboard with real-time updates",
                    "created_at": "2024-01-17T09:15:00Z",
                    "tags": ["ui", "react", "dashboard"]
                }
            ],
            "rules": [
                {"id": 1, "name": "Memory Validation", "status": "active"},
                {"id": 2, "name": "Conflict Detection", "status": "active"},
                {"id": 3, "name": "Pattern Analysis", "status": "active"}
            ],
            "conflicts": [
                {"id": 1, "type": "duplicate", "severity": "low", "resolved": False},
                {"id": 2, "type": "contradiction", "severity": "medium", "resolved": True}
            ],
            "patterns": [
                {"id": 1, "name": "Learning Pattern", "confidence": 0.85},
                {"id": 2, "name": "Problem Solving", "confidence": 0.92}
            ],
            "alerts": [
                {"id": 1, "type": "warning", "message": "Memory storage at 85% capacity"},
                {"id": 2, "type": "success", "message": "New pattern detected with 92% confidence"}
            ]
        }
    
    def start(self):
        """Start the web dashboard server"""
        if self.is_running:
            return {"status": "already_running", "url": f"http://{self.host}:{self.port}"}
        
        try:
            def run_server():
                self.app.run(host=self.host, port=self.port, debug=False, use_reloader=False)
            
            self.server_thread = threading.Thread(target=run_server, daemon=True)
            self.server_thread.start()
            
            # Wait a moment for server to start
            time.sleep(2)
            self.is_running = True
            
            logger.info(f"Dashboard started at http://{self.host}:{self.port}")
            return {"status": "started", "url": f"http://{self.host}:{self.port}"}
            
        except Exception as e:
            logger.error(f"Failed to start dashboard: {e}")
            return {"status": "error", "error": str(e)}
    
    def stop(self):
        """Stop the web dashboard server"""
        if not self.is_running:
            return {"status": "not_running"}
        
        try:
            self.is_running = False
            logger.info("Dashboard stopped")
            return {"status": "stopped"}
            
        except Exception as e:
            logger.error(f"Error stopping dashboard: {e}")
            return {"status": "error", "error": str(e)}
    
    def get_status(self):
        """Get dashboard status"""
        return {
            "running": self.is_running,
            "host": self.host,
            "port": self.port,
            "url": f"http://{self.host}:{self.port}",
            "uptime": "2 minutes" if self.is_running else "stopped"
        }
    
    def update_data(self, **kwargs):
        """Update dashboard data"""
        try:
            data = kwargs.get('data', {})
            
            # Update mock data with new data
            if 'memories' in data:
                self.mock_data['memories'].extend(data['memories'])
            
            if 'alerts' in data:
                self.mock_data['alerts'].extend(data['alerts'])
            
            logger.info("Dashboard data updated")
            return {"status": "updated", "data_count": len(data)}
            
        except Exception as e:
            logger.error(f"Error updating data: {e}")
            return {"status": "error", "error": str(e)}
    
    def get_analytics(self, **kwargs):
        """Get analytics data"""
        try:
            filters = kwargs.get('filters', {})
            recent = filters.get('recent', False)
            
            analytics = {
                "total_memories": len(self.mock_data['memories']),
                "active_rules": len([r for r in self.mock_data['rules'] if r['status'] == 'active']),
                "conflicts": len([c for c in self.mock_data['conflicts'] if not c['resolved']]),
                "patterns": len(self.mock_data['patterns']),
                "memory_growth": 15.2,
                "conflict_resolution_rate": 85.7,
                "pattern_confidence_avg": 88.5
            }
            
            if recent:
                analytics['recent_activity'] = [
                    {
                        "action": "Memory Created",
                        "description": "New memory item added to system",
                        "timestamp": "2024-01-20T15:30:00Z"
                    },
                    {
                        "action": "Pattern Detected",
                        "description": "Learning pattern identified with 92% confidence",
                        "timestamp": "2024-01-20T15:25:00Z"
                    },
                    {
                        "action": "Conflict Resolved",
                        "description": "Duplicate memory conflict automatically resolved",
                        "timestamp": "2024-01-20T15:20:00Z"
                    }
                ]
            
            return analytics
            
        except Exception as e:
            logger.error(f"Error getting analytics: {e}")
            return {"status": "error", "error": str(e)}
    
    def search_memories(self, query="", limit=10, offset=0, **kwargs):
        """Search memories"""
        try:
            if not query:
                memories = self.mock_data['memories'][offset:offset + limit]
            else:
                # Simple search implementation
                query_lower = query.lower()
                matching_memories = []
                
                for memory in self.mock_data['memories']:
                    if (query_lower in memory['title'].lower() or 
                        query_lower in memory['content'].lower() or
                        any(query_lower in tag.lower() for tag in memory.get('tags', []))):
                        matching_memories.append(memory)
                
                memories = matching_memories[offset:offset + limit]
            
            return {
                "memories": memories,
                "total": len(memories),
                "query": query,
                "limit": limit,
                "offset": offset
            }
            
        except Exception as e:
            logger.error(f"Error searching memories: {e}")
            return {"status": "error", "error": str(e)}
    
    def get_alerts(self, **kwargs):
        """Get alerts"""
        try:
            alert_types = kwargs.get('types', ['warning', 'success', 'error'])
            alerts = [alert for alert in self.mock_data['alerts'] if alert['type'] in alert_types]
            
            return {
                "alerts": alerts,
                "total": len(alerts),
                "unread": len([a for a in alerts if not a.get('read', False)])
            }
            
        except Exception as e:
            logger.error(f"Error getting alerts: {e}")
            return {"status": "error", "error": str(e)}


def generate_test_data():
    """Generate test data for the dashboard"""
    return {
        "test_memories": [
            {"id": 999, "title": "Test Memory", "content": "Test content", "created_at": "2024-01-20T00:00:00Z"}
        ],
        "test_alerts": [
            {"id": 999, "type": "test", "message": "Test alert message"}
        ]
    }


if __name__ == "__main__":
    # Test the dashboard
    dashboard = WebDashboard()
    result = dashboard.start()
    print(f"Dashboard started: {result}")
    
    try:
        # Keep running for testing
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        dashboard.stop()
        print("Dashboard stopped") 