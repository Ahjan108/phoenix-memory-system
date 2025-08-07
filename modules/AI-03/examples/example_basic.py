#!/usr/bin/env python3
"""
AI-03: Evolution Tracker - Basic Example
Phoenix Memory System - Basic evolution tracking demonstration
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from module import Module


def main():
    """Basic evolution tracking example"""
    print("🚀 AI-03: Evolution Tracker - Basic Example")
    print("=" * 50)
    
    # Initialize the module
    print("1. Initializing Evolution Tracker...")
    tracker = Module()
    
    # Check health
    health = tracker.health_check()
    print(f"   Health Status: {health['status']}")
    
    try:
        # Example 1: Track User Activity Changes
        print("\n2. Tracking user activity evolution...")
        
        # Simulate user activity changes over time
        activity_changes = [
            {"old": 3, "new": 5, "hour": "09:00"},
            {"old": 5, "new": 8, "hour": "10:00"},
            {"old": 8, "new": 12, "hour": "11:00"},
            {"old": 12, "new": 10, "hour": "12:00"},
            {"old": 10, "new": 15, "hour": "13:00"}
        ]
        
        for i, change in enumerate(activity_changes):
            result = tracker.process({
                "operation": "track_change",
                "params": {
                    "entity_id": "user_alice",
                    "entity_type": "user",
                    "change_type": "activity_level",
                    "old_value": change["old"],
                    "new_value": change["new"],
                    "metadata": {"time": change["hour"]}
                }
            })
            
            if result["status"] == "success":
                magnitude = result["result"]["magnitude"]
                print(f"   {change['hour']}: Activity {change['old']} → {change['new']} (magnitude: {magnitude:.3f})")
        
        # Example 2: Track System Performance
        print("\n3. Tracking system performance evolution...")
        
        performance_data = [
            {"metric": "response_time", "old": 250.5, "new": 180.2},
            {"metric": "cpu_usage", "old": 0.75, "new": 0.65},
            {"metric": "memory_usage", "old": 0.80, "new": 0.85},
            {"metric": "throughput", "old": 1000, "new": 1250}
        ]
        
        for perf in performance_data:
            result = tracker.process({
                "operation": "track_change",
                "params": {
                    "entity_id": "system_main",
                    "entity_type": "system",
                    "change_type": perf["metric"],
                    "old_value": perf["old"],
                    "new_value": perf["new"]
                }
            })
            
            if result["status"] == "success":
                magnitude = result["result"]["magnitude"]
                direction = "↗️" if perf["new"] > perf["old"] else "↘️"
                print(f"   {perf['metric']}: {perf['old']} → {perf['new']} {direction} (magnitude: {magnitude:.3f})")
        
        # Example 3: Get Evolution History
        print("\n4. Retrieving evolution history...")
        
        history_result = tracker.process({
            "operation": "get_evolution_history",
            "params": {
                "entity_id": "user_alice",
                "days": 1
            }
        })
        
        if history_result["status"] == "success":
            history = history_result["result"]["history"]
            print(f"   ✅ Retrieved {len(history)} evolution events for user_alice")
            
            if history:
                latest = history[-1]
                print(f"   Latest change: {latest['change_type']} (magnitude: {latest['magnitude']:.3f})")
        
        # Example 4: Check for Trends
        print("\n5. Analyzing trends...")
        
        trends_result = tracker.process({
            "operation": "get_trends",
            "params": {
                "entity_id": "user_alice"
            }
        })
        
        if trends_result["status"] == "success":
            trends = trends_result["result"]["trends"]
            print(f"   ✅ Detected {len(trends)} trends for user_alice")
            
            for trend in trends[:2]:  # Show top 2 trends
                print(f"   Trend: {trend['direction']} {trend['trend_type']} "
                      f"(confidence: {trend['confidence']:.3f}, strength: {trend['strength']:.3f})")
        
        # Example 5: Get Statistics
        print("\n6. Getting evolution statistics...")
        
        stats_result = tracker.process({
            "operation": "get_statistics"
        })
        
        if stats_result["status"] == "success":
            stats = stats_result["result"]
            print(f"   ✅ Evolution tracking statistics:")
            print(f"   Total events tracked: {stats['total_events']}")
            print(f"   Total trends detected: {stats['total_trends']}")
            print(f"   High confidence trends: {stats['high_confidence_trends']}")
            print(f"   Recent activity (24h): {stats['recent_activity']} events")
        
        print("\n✅ Basic evolution tracking example completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Error during example: {e}")
        
    finally:
        tracker.close()


if __name__ == "__main__":
    main()