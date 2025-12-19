import json
from youtube_transcript_api import YouTubeTranscriptApi
import whisper # Optional fallback for high-quality Hindi transcription
import yt_dlp
import os

def get_video_id(url):
    return url.split("v=")[-1].split("&")[0]

def get_playlist_urls(playlist_url):
    """Extracts all video URLs from a YouTube playlist."""
    ydl_opts = {'quiet': True, 'extract_flat': True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        result = ydl.extract_info(playlist_url, download=False)
        if 'entries' in result:
            return [f"https://www.youtube.com/watch?v={entry['id']}" for entry in result['entries']]
    return []



def fetch_structured_transcript(video_url):
    video_id = get_video_id(video_url)
    print(f"Processing Video: {video_id}...")

    try:
        # Create an instance first
        # This resolves the 'AttributeError' you saw
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
        transcript = transcript_list.find_transcript(['hi', 'en'])
        data = transcript.fetch()
        
        return {
            "video_id": video_id,
            "language": transcript.language_code,
            "segments": data
        }
    except Exception as e:
        print(f"Transcript API failed. Falling back to Whisper AI... Error: {e}")
        return transcribe_with_whisper(video_url)

def transcribe_with_whisper(video_url):
    # 2. Fallback: Download audio and use OpenAI Whisper for high accuracy
    # This is better for Hindi nuances
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': 'temp_audio.%(ext)s',
        'postprocessors': [{'key': 'FFmpegExtractAudio','preferredcodec': 'mp3'}],
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([video_url])

    model = whisper.load_model("base") # "base" or "small" for VPS efficiency
    result = model.transcribe("temp_audio.mp3", verbose=False)
    
    # Structure segments for our Knowledge Graph
    segments = []
    for segment in result['segments']:
        segments.append({
            "text": segment['text'],
            "start": segment['start'],
            "end": segment['end']
        })

    os.remove("temp_audio.mp3") # Cleanup
    return {"video_id": get_video_id(video_url), "language": result['language'], "segments": segments}

# Usage Example:
if __name__ == "__main__":
    video_url = "https://www.youtube.com/watch?v=YOUR_VIDEO_ID"
    processed_data = fetch_structured_transcript(video_url)
    
    with open("raw_data.json", "w", encoding="utf-8") as f:
        json.dump(processed_data, f, ensure_ascii=False, indent=2)
    print("Successfully saved transcript to raw_data.json")