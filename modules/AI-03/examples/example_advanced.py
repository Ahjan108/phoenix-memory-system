#!/usr/bin/env python3
"""
AI-03: Evolution Tracker - Advanced Example
Phoenix Memory System - Advanced evolution tracking features
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta
import random

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from module import Module


def main():
    """Advanced evolution tracking example"""
    print("🚀 AI-03: Evolution Tracker - Advanced Example")
    print("=" * 60)
    
    # Initialize the module
    print("1. Initializing Evolution Tracker...")
    tracker = Module()
    
    try:
        # Advanced Example 1: Multi-Entity Evolution Monitoring
        print("\n2. Multi-entity evolution monitoring...")
        
        entities = [
            {"id": "ecommerce_site", "type": "website"},
            {"id": "mobile_app", "type": "application"},
            {"id": "api_service", "type": "service"}
        ]
        
        metrics = ["performance", "user_satisfaction", "error_rate", "load_time"]
        
        # Simulate evolution over multiple time periods
        for entity in entities:
            print(f"   Tracking evolution for {entity['id']}...")
            
            for metric in metrics:
                # Generate realistic evolution pattern
                base_value = random.uniform(0.5, 1.0)
                
                for i in range(6):
                    old_value = base_value + (i * 0.1)
                    new_value = old_value + random.uniform(-0.05, 0.15)
                    
                    result = tracker.process({
                        "operation": "track_change",
                        "params": {
                            "entity_id": entity["id"],
                            "entity_type": entity["type"],
                            "change_type": metric,
                            "old_value": old_value,
                            "new_value": new_value,
                            "metadata": {
                                "measurement_period": f"period_{i+1}",
                                "category": "performance_monitoring"
                            }
                        }
                    })
        
        print("   ✅ Multi-entity tracking completed")
        
        # Advanced Example 2: Trend Analysis Across Entities
        print("\n3. Cross-entity trend analysis...")
        
        for entity in entities:
            trends_result = tracker.process({
                "operation": "get_trends",
                "params": {
                    "entity_id": entity["id"]
                }
            })
            
            if trends_result["status"] == "success":
                trends = trends_result["result"]["trends"]
                print(f"   {entity['id']}: {len(trends)} trends detected")
                
                # Analyze trend patterns
                directions = {}
                for trend in trends:
                    direction = trend['direction']
                    directions[direction] = directions.get(direction, 0) + 1
                
                print(f"     Trend directions: {directions}")
                
                # Find strongest trends
                strong_trends = [t for t in trends if t['strength'] > 0.5]
                if strong_trends:
                    strongest = max(strong_trends, key=lambda x: x['strength'])
                    print(f"     Strongest trend: {strongest['direction']} "
                          f"(strength: {strongest['strength']:.3f})")
        
        # Advanced Example 3: Predictive Analysis
        print("\n4. Future state predictions...")
        
        for entity in entities:
            prediction_result = tracker.process({
                "operation": "predict_future_state",
                "params": {
                    "entity_id": entity["id"],
                    "horizon_hours": 48
                }
            })
            
            if prediction_result["status"] == "success":
                prediction = prediction_result["result"]
                
                print(f"   {entity['id']} prediction:")
                if "primary_trend" in prediction:
                    trend = prediction["primary_trend"]
                    print(f"     Direction: {trend['direction']} "
                          f"(confidence: {trend['confidence']:.3f})")
                
                if "predicted_change" in prediction:
                    change = prediction["predicted_change"]
                    print(f"     Expected change: {change['type']} "
                          f"(magnitude: {change['magnitude']:.3f})")
                
                if "risk_factors" in prediction and prediction["risk_factors"]:
                    print(f"     Risk factors: {', '.join(prediction['risk_factors'])}")
        
        # Advanced Example 4: Complex Change Tracking
        print("\n5. Complex data structure evolution...")
        
        # Track evolution of complex objects
        config_evolution = [
            {
                "old": {"timeout": 30, "retries": 3, "cache": True},
                "new": {"timeout": 45, "retries": 5, "cache": True, "compression": True}
            },
            {
                "old": {"timeout": 45, "retries": 5, "cache": True, "compression": True},
                "new": {"timeout": 60, "retries": 5, "cache": False, "compression": True}
            }
        ]
        
        for i, evolution in enumerate(config_evolution):
            result = tracker.process({
                "operation": "track_change",
                "params": {
                    "entity_id": "system_config",
                    "entity_type": "configuration",
                    "change_type": "settings_update",
                    "old_value": evolution["old"],
                    "new_value": evolution["new"],
                    "metadata": {"update_version": f"v1.{i+1}"}
                }
            })
            
            if result["status"] == "success":
                magnitude = result["result"]["magnitude"]
                print(f"   Config update v1.{i+1}: magnitude {magnitude:.3f}")
        
        # Advanced Example 5: Evolution Pattern Analysis
        print("\n6. Evolution pattern analysis...")
        
        # Get comprehensive statistics
        stats_result = tracker.process({
            "operation": "get_statistics"
        })
        
        if stats_result["status"] == "success":
            stats = stats_result["result"]
            
            print(f"   ✅ Comprehensive evolution analysis:")
            print(f"   Total evolution events: {stats['total_events']}")
            print(f"   Trend detection rate: {stats['total_trends']} trends")
            print(f"   Confidence rate: {stats['confidence_rate']:.2%}")
            print(f"   Activity rate: {stats['activity_rate']:.2f} events/hour")
            
            if "events_by_type" in stats:
                print("   Evolution by entity type:")
                for entity_type, count in stats["events_by_type"].items():
                    print(f"     {entity_type}: {count} events")
        
        # Advanced Example 6: Historical Evolution Analysis
        print("\n7. Historical evolution deep dive...")
        
        for entity in entities[:2]:  # Analyze first 2 entities
            history_result = tracker.process({
                "operation": "get_evolution_history",
                "params": {
                    "entity_id": entity["id"],
                    "days": 7
                }
            })
            
            if history_result["status"] == "success":
                history = history_result["result"]["history"]
                
                if history:
                    # Analyze evolution patterns
                    magnitudes = [event["magnitude"] for event in history]
                    avg_magnitude = sum(magnitudes) / len(magnitudes)
                    max_magnitude = max(magnitudes)
                    
                    print(f"   {entity['id']} evolution analysis:")
                    print(f"     Total events: {len(history)}")
                    print(f"     Average change magnitude: {avg_magnitude:.3f}")
                    print(f"     Maximum change magnitude: {max_magnitude:.3f}")
                    
                    # Find most significant changes
                    significant = [e for e in history if e["magnitude"] > avg_magnitude * 1.5]
                    if significant:
                        print(f"     Significant changes: {len(significant)}")
                        latest_significant = significant[-1]
                        print(f"     Latest significant: {latest_significant['change_type']} "
                              f"(magnitude: {latest_significant['magnitude']:.3f})")
        
        print("\n✅ Advanced evolution tracking example completed successfully!")
        print("📊 Advanced Features Demonstrated:")
        print("   - Multi-entity evolution monitoring")
        print("   - Cross-entity trend analysis")
        print("   - Predictive state modeling")
        print("   - Complex data structure tracking")
        print("   - Pattern recognition and analysis")
        print("   - Historical evolution deep dive")
        
    except Exception as e:
        print(f"\n❌ Error during advanced example: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        tracker.close()


if __name__ == "__main__":
    main()