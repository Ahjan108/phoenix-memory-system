#!/usr/bin/env python3
"""
AI-03: Evolution Tracker - Integration Example
Phoenix Memory System - Integration demonstration
"""

import sys
from pathlib import Path

# Add parent directory to path for imports  
sys.path.append(str(Path(__file__).parent.parent))

from module import Module


def main():
    """Integration example"""
    print("🚀 AI-03: Evolution Tracker - Integration Example")
    
    tracker = Module()
    
    try:
        # Track business metrics evolution
        business_changes = [
            {"metric": "revenue", "old": 10000, "new": 12500},
            {"metric": "users", "old": 500, "new": 650},
            {"metric": "satisfaction", "old": 4.2, "new": 4.7}
        ]
        
        for change in business_changes:
            result = tracker.process({
                "operation": "track_change",
                "params": {
                    "entity_id": "business_metrics",
                    "entity_type": "business",
                    "change_type": change["metric"],
                    "old_value": change["old"],
                    "new_value": change["new"]
                }
            })
            
            if result["status"] == "success":
                print(f"✅ Tracked {change['metric']}: {change['old']} → {change['new']}")
        
        # Get evolution trends
        trends_result = tracker.process({
            "operation": "get_trends",
            "params": {"entity_id": "business_metrics"}
        })
        
        if trends_result["status"] == "success":
            trends = trends_result["result"]["trends"]
            print(f"✅ Found {len(trends)} business trends")
        
        # Make future prediction
        prediction_result = tracker.process({
            "operation": "predict_future_state",
            "params": {
                "entity_id": "business_metrics",
                "horizon_hours": 168  # 1 week
            }
        })
        
        if prediction_result["status"] == "success":
            prediction = prediction_result["result"]
            print(f"✅ Future prediction generated")
            if "primary_trend" in prediction:
                trend = prediction["primary_trend"]
                print(f"   Expected direction: {trend['direction']}")
        
        print("✅ Integration example completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        
    finally:
        tracker.close()


if __name__ == "__main__":
    main()
