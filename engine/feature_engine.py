import math
from config.settings import INTERVAL_SECONDS

def compute_features(events):
    if not events:
        return {"density": 0, "switch_rate": 0, "entropy": 0, "idle_ratio": 1.0}
    
    density = len(events) / INTERVAL_SECONDS
    switches = sum(1 for e in events if e["type"] == "app_switch")
    switch_rate = switches / INTERVAL_SECONDS
    
    # Calculate Shannon Entropy of event types
    type_counts = {}
    for e in events:
        type_counts[e["type"]] = type_counts.get(e["type"], 0) + 1
    entropy = -sum((c/len(events)) * math.log2(c/len(events)) for c in type_counts.values())
    
    idle_ratio = max(0, 1.0 - (len(events) * 0.5) / INTERVAL_SECONDS) # Rough estimation

    return {"density": density, "switch_rate": switch_rate, "entropy": entropy, "idle_ratio": idle_ratio}