#!/usr/bin/env python3
"""
AI-09 Core Implementation - Regression Guard
Phoenix Memory System - Quality Regression Detection
"""

import json
import logging
import statistics
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)


class RegressionGuard:
    """Regression Guard - Detects quality regressions in system metrics"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize the regression guard"""
        self.config = config or {}
        self.alerts = []
        self.quality_history = []
        self.thresholds = self.config.get('thresholds', {
            'quality_drop': 0.1,
            'confidence_min': 0.7,
            'alert_cooldown_hours': 24
        })
        logger.info("Regression Guard initialized")
    
    def detect_regression(self, data: List[Dict[str, Any]], threshold: float = None) -> Dict[str, Any]:
        """Detect quality regressions in the provided data"""
        try:
            if not data:
                return {"regressions": [], "status": "no_data"}
            
            # Parse quality data
            metrics = []
            for item in data:
                quality_value = item.get('quality', item.get('value', 0.0))
                if isinstance(quality_value, (int, float)):
                    metrics.append(float(quality_value))
            
            if len(metrics) < 2:
                return {"regressions": [], "status": "insufficient_data"}
            
            # Detect regressions
            regressions = []
            for i in range(1, len(metrics)):
                quality_drop = metrics[i-1] - metrics[i]
                if quality_drop > (threshold or self.thresholds['quality_drop']):
                    severity = 'low'
                    if quality_drop > 0.3:
                        severity = 'critical'
                    elif quality_drop > 0.2:
                        severity = 'high'
                    elif quality_drop > 0.1:
                        severity = 'medium'
                    
                    confidence = min(0.95, 0.5 + (quality_drop / 0.1) * 0.3)
                    
                    regressions.append({
                        'type': 'sudden_drop',
                        'severity': severity,
                        'quality_drop': quality_drop,
                        'confidence': confidence,
                        'description': f"Quality drop of {quality_drop:.3f} detected"
                    })
            
            return {
                "regressions": regressions,
                "total_detected": len(regressions),
                "status": "success"
            }
            
        except Exception as e:
            logger.error(f"Error detecting regressions: {e}")
            return {"regressions": [], "status": "error", "error": str(e)}
    
    def analyze_quality_trends(self, data: List[Dict[str, Any]], time_window: str = "7d") -> Dict[str, Any]:
        """Analyze quality trends over time"""
        try:
            metrics = []
            for item in data:
                quality_value = item.get('quality', item.get('value', 0.0))
                if isinstance(quality_value, (int, float)):
                    metrics.append(float(quality_value))
            
            if not metrics:
                return {"trends": [], "status": "no_data"}
            
            # Calculate basic statistics
            avg_quality = statistics.mean(metrics)
            min_quality = min(metrics)
            max_quality = max(metrics)
            std_dev = statistics.stdev(metrics) if len(metrics) > 1 else 0
            
            # Simple trend calculation
            if len(metrics) >= 2:
                trend = (metrics[-1] - metrics[0]) / len(metrics)
                trend_direction = "improving" if trend > 0.01 else "declining" if trend < -0.01 else "stable"
            else:
                trend = 0
                trend_direction = "stable"
            
            return {
                "trends": [{
                    'avg_quality': avg_quality,
                    'min_quality': min_quality,
                    'max_quality': max_quality,
                    'std_dev': std_dev,
                    'trend': trend,
                    'trend_direction': trend_direction,
                    'data_points': len(metrics)
                }],
                "status": "success"
            }
            
        except Exception as e:
            logger.error(f"Error analyzing quality trends: {e}")
            return {"trends": [], "status": "error", "error": str(e)}
    
    def get_regression_alerts(self, severity_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get current regression alerts"""
        try:
            alerts = []
            for alert in self.alerts:
                if not severity_filter or alert.get('severity') == severity_filter:
                    alerts.append(alert)
            return alerts
        except Exception as e:
            logger.error(f"Error getting regression alerts: {e}")
            return []
    
    def validate_regression(self, regression_id: str, validation_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate a detected regression"""
        try:
            confirmed = validation_data.get('confirmed', False)
            return {
                "status": "success",
                "alert_id": regression_id,
                "validation_result": "confirmed" if confirmed else "false_positive"
            }
        except Exception as e:
            logger.error(f"Error validating regression: {e}")
            return {"status": "error", "error": str(e)}
    
    def process_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process incoming data for regression detection"""
        try:
            if 'quality_data' in data:
                return self.detect_regression(data['quality_data'])
            elif 'trend_data' in data:
                return self.analyze_quality_trends(data['trend_data'])
            else:
                return {"status": "error", "error": "Unknown data format"}
        except Exception as e:
            logger.error(f"Error processing data: {e}")
            return {"status": "error", "error": str(e)}
    
    def cleanup(self) -> None:
        """Clean up resources"""
        try:
            # Clear old data
            self.alerts = self.alerts[-100:]  # Keep only last 100 alerts
            self.quality_history = self.quality_history[-1000:]  # Keep only last 1000 metrics
            logger.info("Regression Guard cleanup completed")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get regression guard statistics"""
        try:
            total_alerts = len(self.alerts)
            avg_quality = statistics.mean(self.quality_history) if self.quality_history else 0.0
            
            return {
                "total_alerts": total_alerts,
                "average_quality": avg_quality,
                "data_points": len(self.quality_history),
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {"status": "error", "error": str(e)} 