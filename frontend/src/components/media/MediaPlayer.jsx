import React, { useEffect, useState } from 'react';
import { Play, Pause, Volume2 } from 'lucide-react';
import { formatTime } from '../../utils/formatters';

export default function MediaPlayer({ fileUrl, fileType, playerHook }) {
  const { mediaRef, isPlaying, currentTime, duration, togglePlay, seekTo } = playerHook;
  
  // Minimal custom controls overlaid on video, or just native controls for simplicity
  // The requirements mention HTML5 <audio> or <video> player.
  
  if (!fileUrl) return null;

  return (
    <div className="bg-black rounded-lg overflow-hidden relative shadow-lg">
      {fileType === 'video' ? (
        <video 
          ref={mediaRef} 
          src={fileUrl} 
          className="w-full max-h-64 object-contain"
          controls
        />
      ) : (
        <div className="p-6 flex flex-col items-center bg-gray-900 text-white">
          <audio ref={mediaRef} src={fileUrl} />
          
          <div className="text-xl font-medium mb-4">Audio Playback</div>
          
          <div className="flex items-center w-full justify-between mb-2">
            <span className="text-xs text-gray-400">{formatTime(currentTime)}</span>
            <div className="flex-1 mx-4 h-2 bg-gray-700 rounded-full overflow-hidden cursor-pointer"
                 onClick={(e) => {
                   const rect = e.currentTarget.getBoundingClientRect();
                   const pct = (e.clientX - rect.left) / rect.width;
                   seekTo(pct * duration);
                 }}>
              <div 
                className="h-full bg-blue-500" 
                style={{ width: `${(currentTime / duration) * 100}%` }}
              />
            </div>
            <span className="text-xs text-gray-400">{formatTime(duration)}</span>
          </div>

          <div className="flex items-center space-x-6 mt-4">
            <button onClick={togglePlay} className="p-3 bg-blue-600 rounded-full hover:bg-blue-500 transition">
              {isPlaying ? <Pause className="w-6 h-6" /> : <Play className="w-6 h-6 ml-1" />}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
