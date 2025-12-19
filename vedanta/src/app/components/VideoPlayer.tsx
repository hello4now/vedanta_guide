"use client";
import YouTube from 'react-youtube';

export default function VideoPlayer({ videoId, startSeconds }: { videoId: string, startSeconds: number }) {
  const opts = {
    height: '390',
    width: '100%',
    playerVars: {
      autoplay: 1,
      start: startSeconds, // Starts the video at the specific reference point
    },
  };

  return (
    <div className="rounded-xl overflow-hidden shadow-lg border border-orange-200">
      <YouTube videoId={videoId} opts={opts} />
    </div>
  );
}