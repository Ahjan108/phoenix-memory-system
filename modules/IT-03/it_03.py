#!/usr/bin/env python3
"""
IT-03 Module - Performance Monitor
Phoenix Memory System - Track Speed, Memory, Accuracy
"""

import json
import logging
import time
import psutil
import threading
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, asdict
from collections import defaultdict, deque

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class PerformanceMetric:
    """Performance metric structure"""
    timestamp: datetime
    module_id: str
    metric_type: str
    value: float
    unit: str
    context: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PerformanceMetric':
        """Create PerformanceMetric from dictionary"""
        if isinstance(data['timestamp'], str):
            data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return cls(**data)


class PerformanceMonitor:
    """Core performance monitoring system"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.metrics_history: Dict[str, deque] = defaultdict(lambda: deque(maxlen=1000))
        self.active_monitors: Dict[str, Dict[str, Any]] = {}
        self.alerts: List[Dict[str, Any]] = []
        self.thresholds = self.config.get('thresholds', {
            'cpu_usage': 80.0,
            'memory_usage': 85.0,
            'response_time': 5.0,
            'error_rate': 5.0
        })
        self.monitoring_enabled = True
        self._lock = threading.RLock()
        
        # Start system monitoring
        self._start_system_monitor()
        logger.info("Performance Monitor initialized")
    
    def _start_system_monitor(self):
        """Start background system monitoring"""
        def system_monitor():
            while self.monitoring_enabled:
                try:
                    # Monitor system resources
                    cpu_percent = psutil.cpu_percent(interval=1)
                    memory = psutil.virtual_memory()
                    disk = psutil.disk_usage('/')
                    
                    # Record system metrics
                    self.record_metric('SYSTEM', 'cpu_usage', cpu_percent, '%', {
                        'cores': psutil.cpu_count(),
                        'load_avg': psutil.getloadavg()
                    })
                    
                    self.record_metric('SYSTEM', 'memory_usage', memory.percent, '%', {
                        'total': memory.total,
                        'available': memory.available,
                        'used': memory.used
                    })
                    
                    self.record_metric('SYSTEM', 'disk_usage', disk.percent, '%', {
                        'total': disk.total,
                        'free': disk.free,
                        'used': disk.used
                    })
                    
                    time.sleep(5)  # Monitor every 5 seconds
                    
                except Exception as e:
                    logger.error(f"System monitor error: {e}")
                    time.sleep(10)
        
        self._system_monitor_thread = threading.Thread(target=system_monitor, daemon=True)
        self._system_monitor_thread.start()
    
    def record_metric(self, module_id: str, metric_type: str, value: float, 
                     unit: str, context: Optional[Dict[str, Any]] = None):
        """Record a performance metric"""
        with self._lock:
            metric = PerformanceMetric(
                timestamp=datetime.now(),
                module_id=module_id,
                metric_type=metric_type,
                value=value,
                unit=unit,
                context=context or {}
            )
            
            key = f"{module_id}_{metric_type}"
            self.metrics_history[key].append(metric)
            
            # Check thresholds and generate alerts
            self._check_thresholds(metric)
            
        logger.debug(f"Recorded metric: {module_id}.{metric_type} = {value}{unit}")
    
    def _check_thresholds(self, metric: PerformanceMetric):
        """Check if metric exceeds thresholds"""
        threshold_key = metric.metric_type
        if threshold_key in self.thresholds:
            threshold = self.thresholds[threshold_key]
            if metric.value > threshold:
                alert = {
                    'timestamp': datetime.now(),
                    'module_id': metric.module_id,
                    'metric_type': metric.metric_type,
                    'value': metric.value,
                    'threshold': threshold,
                    'severity': 'high' if metric.value > threshold * 1.5 else 'medium'
                }
                self.alerts.append(alert)
                logger.warning(f"Performance alert: {metric.module_id}.{metric.metric_type} = {metric.value} (threshold: {threshold})")
    
    def get_metrics(self, module_id: Optional[str] = None, 
                   metric_type: Optional[str] = None, 
                   time_range: Optional[timedelta] = None) -> List[PerformanceMetric]:
        """Get metrics with optional filtering"""
        with self._lock:
            results = []
            cutoff_time = datetime.now() - time_range if time_range else None
            
            for key, metrics in self.metrics_history.items():
                if module_id and not key.startswith(f"{module_id}_"):
                    continue
                if metric_type and not key.endswith(f"_{metric_type}"):
                    continue
                
                for metric in metrics:
                    if cutoff_time and metric.timestamp < cutoff_time:
                        continue
                    results.append(metric)
            
            return sorted(results, key=lambda x: x.timestamp)
    
    def get_statistics(self, module_id: Optional[str] = None, 
                      metric_type: Optional[str] = None,
                      time_range: Optional[timedelta] = None) -> Dict[str, Any]:
        """Get statistical summary of metrics"""
        metrics = self.get_metrics(module_id, metric_type, time_range)
        
        if not metrics:
            return {}
        
        values = [m.value for m in metrics]
        stats = {
            'count': len(metrics),
            'min': min(values),
            'max': max(values),
            'avg': sum(values) / len(values),
            'latest': values[-1] if values else None,
            'time_range': {
                'start': metrics[0].timestamp.isoformat() if metrics else None,
                'end': metrics[-1].timestamp.isoformat() if metrics else None
            }
        }
        
        return stats
    
    def monitor_module(self, module_id: str, callback: Optional[Callable] = None):
        """Start monitoring a specific module"""
        with self._lock:
            self.active_monitors[module_id] = {
                'started_at': datetime.now(),
                'callback': callback,
                'metrics_count': 0
            }
        logger.info(f"Started monitoring module: {module_id}")
    
    def stop_monitoring(self, module_id: str):
        """Stop monitoring a specific module"""
        with self._lock:
            if module_id in self.active_monitors:
                del self.active_monitors[module_id]
        logger.info(f"Stopped monitoring module: {module_id}")
    
    def get_alerts(self, severity: Optional[str] = None, 
                  time_range: Optional[timedelta] = None) -> List[Dict[str, Any]]:
        """Get performance alerts"""
        with self._lock:
            alerts = self.alerts.copy()
        
        if severity:
            alerts = [a for a in alerts if a['severity'] == severity]
        
        if time_range:
            cutoff_time = datetime.now() - time_range
            alerts = [a for a in alerts if a['timestamp'] > cutoff_time]
        
        return alerts
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get current system status"""
        try:
            cpu_percent = psutil.cpu_percent()
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            return {
                'cpu_usage': cpu_percent,
                'memory_usage': memory.percent,
                'memory_available': memory.available,
                'disk_usage': disk.percent,
                'disk_free': disk.free,
                'active_monitors': len(self.active_monitors),
                'total_metrics': sum(len(metrics) for metrics in self.metrics_history.values()),
                'active_alerts': len([a for a in self.alerts if a['timestamp'] > datetime.now() - timedelta(hours=1)])
            }
        except Exception as e:
            logger.error(f"Error getting system status: {e}")
            return {'error': str(e)}
    
    def health_check(self) -> Dict[str, Any]:
        """Perform health check"""
        return {
            'status': 'healthy' if self.monitoring_enabled else 'unhealthy',
            'monitoring_enabled': self.monitoring_enabled,
            'active_monitors': len(self.active_monitors),
            'metrics_history_size': sum(len(metrics) for metrics in self.metrics_history.values()),
            'recent_alerts': len([a for a in self.alerts if a['timestamp'] > datetime.now() - timedelta(minutes=5)])
        }
    
    def shutdown(self):
        """Shutdown the performance monitor"""
        self.monitoring_enabled = False
        logger.info("Performance Monitor shutdown")


class ModulePerformanceTracker:
    """Track performance of individual modules"""
    
    def __init__(self, monitor: PerformanceMonitor):
        self.monitor = monitor
        self.module_timers: Dict[str, Dict[str, float]] = {}
        self.module_counters: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
    
    def start_operation(self, module_id: str, operation: str):
        """Start timing an operation"""
        key = f"{module_id}_{operation}"
        self.module_timers[key] = time.time()
        self.module_counters[module_id][operation] += 1
    
    def end_operation(self, module_id: str, operation: str, success: bool = True):
        """End timing an operation and record metrics"""
        key = f"{module_id}_{operation}"
        if key in self.module_timers:
            duration = time.time() - self.module_timers[key]
            
            # Record timing metric
            self.monitor.record_metric(module_id, 'response_time', duration, 'seconds', {
                'operation': operation,
                'success': success
            })
            
            # Record throughput metric
            self.monitor.record_metric(module_id, 'throughput', 
                                     1.0 / duration if duration > 0 else 0, 'ops/sec', {
                'operation': operation,
                'success': success
            })
            
            # Record success rate
            total_ops = self.module_counters[module_id][operation]
            success_ops = self.module_counters[module_id].get(f"{operation}_success", 0)
            if success:
                success_ops += 1
                self.module_counters[module_id][f"{operation}_success"] = success_ops
            
            success_rate = (success_ops / total_ops * 100) if total_ops > 0 else 0
            self.monitor.record_metric(module_id, 'success_rate', success_rate, '%', {
                'operation': operation,
                'total_operations': total_ops,
                'successful_operations': success_ops
            })
            
            del self.module_timers[key]
    
    def record_memory_usage(self, module_id: str, memory_bytes: int):
        """Record memory usage for a module"""
        memory_mb = memory_bytes / (1024 * 1024)
        self.monitor.record_metric(module_id, 'memory_usage', memory_mb, 'MB', {
            'bytes': memory_bytes
        })
    
    def record_accuracy(self, module_id: str, accuracy_percent: float, context: Dict[str, Any]):
        """Record accuracy metric for a module"""
        self.monitor.record_metric(module_id, 'accuracy', accuracy_percent, '%', context)
    
    def get_module_stats(self, module_id: str, time_range: Optional[timedelta] = None) -> Dict[str, Any]:
        """Get performance statistics for a module"""
        stats = {}
        
        # Get response time stats
        response_stats = self.monitor.get_statistics(module_id, 'response_time', time_range)
        if response_stats:
            stats['response_time'] = response_stats
        
        # Get throughput stats
        throughput_stats = self.monitor.get_statistics(module_id, 'throughput', time_range)
        if throughput_stats:
            stats['throughput'] = throughput_stats
        
        # Get success rate stats
        success_stats = self.monitor.get_statistics(module_id, 'success_rate', time_range)
        if success_stats:
            stats['success_rate'] = success_stats
        
        # Get memory usage stats
        memory_stats = self.monitor.get_statistics(module_id, 'memory_usage', time_range)
        if memory_stats:
            stats['memory_usage'] = memory_stats
        
        # Get accuracy stats
        accuracy_stats = self.monitor.get_statistics(module_id, 'accuracy', time_range)
        if accuracy_stats:
            stats['accuracy'] = accuracy_stats
        
        return stats


def generate_test_data():
    """Generate test data for performance monitoring"""
    return {
        'sample_modules': [
            'DF-01', 'AI-01', 'UI-01', 'EN-01', 'IT-01', 'IT-02'
        ],
        'sample_operations': [
            'process', 'health_check', 'test', 'generate_data', 'send_message'
        ],
        'sample_metrics': [
            'response_time', 'throughput', 'success_rate', 'memory_usage', 'accuracy'
        ]
    }
