import json
import os
import re
from vector_service import VectorService

def parse_summary_into_segments(text, video_id):
    """
    Parses raw summary text into segments with timestamps.
    Example line: "Health and well-being (8:37-10:29)"
    """
    segments = []
    # Pattern for timestamps like (8:37-10:29), (0:47), or (1:02:47)
    timestamp_pattern = r"\((\d+(?::\d+)+)(?:-(\d+(?::\d+)+))?\)"
    
    matches = list(re.finditer(timestamp_pattern, text))
    last_end = 0
    
    for match in matches:
        start_pos = match.start()
        # Content is the text since the last timestamp ended
        content = text[last_end:start_pos].strip()
        
        # If there's content, process it
        if content:
            start_str = match.group(1)
            # Convert timestamp to seconds
            parts = list(map(int, start_str.split(':')))
            if len(parts) == 2:
                start_seconds = parts[0] * 60 + parts[1]
            elif len(parts) == 3:
                start_seconds = parts[0] * 3600 + parts[1] * 60 + parts[2]
            else:
                start_seconds = 0

            # Clean up leading/trailing punctuation and bullet points
            content = re.sub(r'^[\*\-\d\.\s,;:]+', '', content)
            content = re.sub(r'[\s,;:.]+$', '', content).strip()
            
            if content:
                segments.append({
                    "text": content,
                    "start": start_seconds,
                    "timestamp_str": start_str,
                    "video_url": f"https://youtu.be/{video_id}?t={start_seconds}"
                })
        
        last_end = match.end()
    
    if not segments:
        # Fallback if no timestamps
        segments.append({
            "text": text.strip(),
            "start": 0,
            "timestamp_str": "0:00",
            "video_url": f"https://youtu.be/{video_id}"
        })
    
    return segments

def ingest_summary_text(video_url, summary_text):
    """
    Main ingestion function.
    """
    video_id_match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11})", video_url)
    if not video_id_match:
        print("Invalid YouTube URL.")
        return
    
    video_id = video_id_match.group(1)
    segments = parse_summary_into_segments(summary_text, video_id)
    
    # Save structured JSON for backup
    os.makedirs("summaries", exist_ok=True)
    with open(f"summaries/{video_id}.json", "w", encoding="utf-8") as f:
        json.dump({
            "video_id": video_id,
            "url": video_url,
            "segments": segments
        }, f, indent=4, ensure_ascii=False)
    
    # Store in Vector DB
    vector_db = VectorService()
    vector_db.add_summary_segments(video_id, segments)
    print(f"Successfully ingested summary for video: {video_id}")

if __name__ == "__main__":
    import sys
    print("--- Vedanta Guide: Summary Ingestion ---")
    
    # New: Bulk ingestion from JSON file
    queue_file = "ingest_queue.json"
    if os.path.exists(queue_file):
        try:
            with open(queue_file, "r", encoding="utf-8") as f:
                queue = json.load(f)
            
            if isinstance(queue, list) and len(queue) > 0:
                print(f"Found {len(queue)} items in {queue_file}. Starting ingestion...")
                for item in queue:
                    if item.get("url") and item.get("summary"):
                        ingest_summary_text(item["url"], item["summary"])
                print("\nBatch ingestion complete.")
                # Optional: Delete or rename the file after successful ingestion?
                # For now, let's just keep it.
                sys.exit(0)
        except Exception as e:
            print(f"Error reading {queue_file}: {e}")

    # Fallback to manual entry if no file is found
    url = input("Enter YouTube Video URL: ").strip()
    print("Paste the summary text below (Press Ctrl+D or Ctrl+Z then Enter to finish):")
    summary = sys.stdin.read().strip()
    
    if url and summary:
        ingest_summary_text(url, summary)
    else:
        print("No ingestion queue found and no manual input provided. Aborting.")
