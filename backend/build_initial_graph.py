import os
from ingest_video import fetch_structured_transcript
from extract_graph import process_transcript_to_graph
import json

# 1. Select your target video
video_url = "https://youtu.be/SfWbWPmbjKg?si=nzw_DC6Sh1Mfo4w7" # Replace with a real Vedanta video URL

def build_graph_for_video(url):
    # A. Fetch transcript with timestamps
    print(f"--- Phase 1: Transcribing {url} ---")
    raw_data = fetch_structured_transcript(url)
    
    # Save locally as a checkpoint
    with open("temp_transcript.json", "w", encoding="utf-8") as f:
        json.dump(raw_data, f, indent=2)

    # B. Extract and push to Neo4j
    print(f"--- Phase 2: Building Knowledge Graph in Neo4j ---")
    process_transcript_to_graph("temp_transcript.json")
    
    print("--- Success! Video indexed in the Knowledge Graph ---")

if __name__ == "__main__":
    build_graph_for_video(video_url)