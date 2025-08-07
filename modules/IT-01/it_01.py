#!/usr/bin/env python3
"""
IT-01 Module - Integration Hub
Phoenix Memory System - Message Bus for Inter-Module Communication
"""

import json
import logging
import threading
import time
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional, Callable
from queue import Queue, Empty
from dataclasses import dataclass, asdict

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Message:
    """Message structure for inter-module communication"""
    id: str
    source: str
    destination: str
    message_type: str
    payload: Dict[str, Any]
    timestamp: datetime
    priority: int = 0
    ttl: Optional[int] = None  # Time to live in seconds
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Message':
        """Create Message from dictionary"""
        if isinstance(data['timestamp'], str):
            data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return cls(**data)


class MessageBus:
    """Core message bus implementation"""
    
    def __init__(self):
        self.subscribers: Dict[str, List[Callable]] = {}
        self.message_queue: Queue = Queue()
        self.running = False
        self.message_history: List[Message] = []
        self.max_history = 1000
        self.stats = {
            'messages_sent': 0,
            'messages_received': 0,
            'messages_delivered': 0,
            'messages_failed': 0,
            'active_subscribers': 0
        }
        self._lock = threading.RLock()
    
    def start(self):
        """Start the message bus"""
        self.running = True
        self._processor_thread = threading.Thread(target=self._process_messages, daemon=True)
        self._processor_thread.start()
        logger.info("Message bus started")
    
    def stop(self):
        """Stop the message bus"""
        self.running = False
        logger.info("Message bus stopped")
    
    def subscribe(self, topic: str, callback: Callable):
        """Subscribe to a topic"""
        with self._lock:
            if topic not in self.subscribers:
                self.subscribers[topic] = []
            self.subscribers[topic].append(callback)
            self.stats['active_subscribers'] = sum(len(callbacks) for callbacks in self.subscribers.values())
        logger.info(f"Subscribed to topic: {topic}")
    
    def unsubscribe(self, topic: str, callback: Callable):
        """Unsubscribe from a topic"""
        with self._lock:
            if topic in self.subscribers and callback in self.subscribers[topic]:
                self.subscribers[topic].remove(callback)
                if not self.subscribers[topic]:
                    del self.subscribers[topic]
                self.stats['active_subscribers'] = sum(len(callbacks) for callbacks in self.subscribers.values())
        logger.info(f"Unsubscribed from topic: {topic}")
    
    def publish(self, message: Message):
        """Publish a message to the bus"""
        with self._lock:
            self.message_queue.put(message)
            self.stats['messages_sent'] += 1
            self.message_history.append(message)
            
            # Trim history if too long
            if len(self.message_history) > self.max_history:
                self.message_history = self.message_history[-self.max_history:]
        
        logger.info(f"Published message {message.id} from {message.source} to {message.destination}")
    
    def _process_messages(self):
        """Process messages in the queue"""
        while self.running:
            try:
                message = self.message_queue.get(timeout=1)
                self._deliver_message(message)
            except Empty:
                continue
            except Exception as e:
                logger.error(f"Error processing message: {e}")
    
    def _deliver_message(self, message: Message):
        """Deliver message to subscribers"""
        try:
            # Check TTL
            if message.ttl and (datetime.now() - message.timestamp).total_seconds() > message.ttl:
                logger.warning(f"Message {message.id} expired")
                self.stats['messages_failed'] += 1
                return
            
            # Find subscribers for destination
            subscribers = self.subscribers.get(message.destination, [])
            if not subscribers:
                # Try wildcard subscribers
                subscribers = self.subscribers.get('*', [])
            
            if subscribers:
                for callback in subscribers:
                    try:
                        callback(message)
                        self.stats['messages_delivered'] += 1
                    except Exception as e:
                        logger.error(f"Error in subscriber callback: {e}")
                        self.stats['messages_failed'] += 1
            else:
                logger.warning(f"No subscribers for destination: {message.destination}")
                self.stats['messages_failed'] += 1
            
            self.stats['messages_received'] += 1
            
        except Exception as e:
            logger.error(f"Error delivering message: {e}")
            self.stats['messages_failed'] += 1
    
    def get_stats(self) -> Dict[str, Any]:
        """Get message bus statistics"""
        return {
            'stats': self.stats.copy(),
            'subscribers': {topic: len(callbacks) for topic, callbacks in self.subscribers.items()},
            'queue_size': self.message_queue.qsize(),
            'history_size': len(self.message_history)
        }
    
    def get_message_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent message history"""
        return [msg.to_dict() for msg in self.message_history[-limit:]]


class IntegrationHub:
    """Integration Hub - Main class for inter-module communication"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.message_bus = MessageBus()
        self.registered_modules: Dict[str, Dict[str, Any]] = {}
        self.module_connections: Dict[str, List[str]] = {}
        self.routing_rules: List[Dict[str, Any]] = []
        
        # Start message bus
        self.message_bus.start()
        logger.info("Integration Hub initialized")
    
    def register_module(self, module_id: str, module_info: Dict[str, Any]):
        """Register a module with the integration hub"""
        self.registered_modules[module_id] = {
            'info': module_info,
            'registered_at': datetime.now(),
            'status': 'active'
        }
        logger.info(f"Module {module_id} registered")
    
    def unregister_module(self, module_id: str):
        """Unregister a module"""
        if module_id in self.registered_modules:
            del self.registered_modules[module_id]
            logger.info(f"Module {module_id} unregistered")
    
    def send_message(self, source: str, destination: str, message_type: str, 
                    payload: Dict[str, Any], priority: int = 0, ttl: Optional[int] = None) -> str:
        """Send a message between modules"""
        message = Message(
            id=str(uuid.uuid4()),
            source=source,
            destination=destination,
            message_type=message_type,
            payload=payload,
            timestamp=datetime.now(),
            priority=priority,
            ttl=ttl
        )
        
        self.message_bus.publish(message)
        return message.id
    
    def broadcast_message(self, source: str, message_type: str, payload: Dict[str, Any]) -> str:
        """Broadcast message to all modules"""
        return self.send_message(source, '*', message_type, payload)
    
    def subscribe_to_module(self, subscriber_id: str, target_module: str, callback: Callable):
        """Subscribe to messages from a specific module"""
        self.message_bus.subscribe(target_module, callback)
        logger.info(f"{subscriber_id} subscribed to {target_module}")
    
    def add_routing_rule(self, rule: Dict[str, Any]):
        """Add a routing rule for message processing"""
        self.routing_rules.append(rule)
        logger.info(f"Added routing rule: {rule.get('name', 'unnamed')}")
    
    def get_module_status(self, module_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a specific module"""
        return self.registered_modules.get(module_id)
    
    def get_all_modules(self) -> Dict[str, Dict[str, Any]]:
        """Get all registered modules"""
        return self.registered_modules.copy()
    
    def get_hub_stats(self) -> Dict[str, Any]:
        """Get integration hub statistics"""
        return {
            'registered_modules': len(self.registered_modules),
            'message_bus_stats': self.message_bus.get_stats(),
            'routing_rules': len(self.routing_rules),
            'uptime': (datetime.now() - self.message_bus.message_history[0].timestamp).total_seconds() if self.message_bus.message_history else 0
        }
    
    def health_check(self) -> Dict[str, Any]:
        """Perform health check"""
        return {
            'status': 'healthy' if self.message_bus.running else 'unhealthy',
            'message_bus_running': self.message_bus.running,
            'registered_modules': len(self.registered_modules),
            'queue_size': self.message_bus.message_queue.qsize()
        }
    
    def shutdown(self):
        """Shutdown the integration hub"""
        self.message_bus.stop()
        logger.info("Integration Hub shutdown")


def generate_test_data():
    """Generate test data for the integration hub"""
    return {
        'sample_messages': [
            {
                'source': 'DF-01',
                'destination': 'AI-01',
                'message_type': 'data_ready',
                'payload': {'data_id': 'test_123', 'size': 1024}
            },
            {
                'source': 'AI-01',
                'destination': 'UI-01',
                'message_type': 'analysis_complete',
                'payload': {'result': 'conflict_detected', 'confidence': 0.85}
            },
            {
                'source': 'UI-01',
                'destination': 'DF-01',
                'message_type': 'save_request',
                'payload': {'action': 'save', 'data': {'key': 'value'}}
            }
        ],
        'sample_modules': [
            {'id': 'DF-01', 'name': 'Database Foundation', 'type': 'data'},
            {'id': 'AI-01', 'name': 'Conflict Detector', 'type': 'ai'},
            {'id': 'UI-01', 'name': 'Web Dashboard', 'type': 'ui'}
        ]
    }
