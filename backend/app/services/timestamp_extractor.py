def extract_timestamps(source_chunks: list) -> list:
    """
    Examines retrieved source chunks and extracts deduplicated timestamp ranges.
    Returns: [{"topic": "...", "start": 45.2, "end": 67.8}]
    """
    timestamps = []
    
    for chunk in source_chunks:
        start = chunk.get("start")
        end = chunk.get("end")
        text = chunk.get("text", "")
        
        if start is not None and end is not None:
            # Generate a brief topic from the chunk (first 5 words)
            words = text.split()
            topic = " ".join(words[:5]) + "..." if len(words) > 5 else text
            
            timestamps.append({
                "topic": topic,
                "start": start,
                "end": end
            })
            
    # Naive deduplication/merging could be implemented here
    # For now, we return sorted unique ranges
    timestamps.sort(key=lambda x: x["start"])
    
    merged = []
    for t in timestamps:
        if not merged:
            merged.append(t)
        else:
            last = merged[-1]
            # If overlapping or very close (within 5 seconds)
            if t["start"] <= last["end"] + 5.0:
                last["end"] = max(last["end"], t["end"])
            else:
                merged.append(t)
                
    return merged
