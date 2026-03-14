def classify_state(features, mode):
    idle_threshold = 0.85 if mode == "Passive Mode" else 0.5
    
    if features["idle_ratio"] > idle_threshold:
        return "IDLE"
    
    # Volatile behavior: high context switching or highly random input patterns
    if features["switch_rate"] > 0.05 or features["entropy"] > 1.2:
        return "VOLATILE"
        
    return "STABLE"