import React from 'react';
import { PlayCircle } from 'lucide-react';
import { formatTime } from '../../utils/formatters';

export default function TimestampList({ timestamps, onTimestampClick, currentTime }) {
  if (!timestamps || timestamps.length === 0) return null;

  return (
    <div className="bg-white border rounded-xl shadow-sm overflow-hidden flex flex-col">
      <div className="p-4 border-b bg-gray-50 font-semibold text-gray-700">
        Extracted Topics
      </div>
      <div className="overflow-y-auto max-h-60 p-2">
        {timestamps.map((ts, idx) => {
          const isActive = currentTime >= ts.start && currentTime < ts.end;
          
          return (
            <button
              key={idx}
              onClick={() => onTimestampClick(ts.start)}
              className={`w-full flex items-center justify-between p-3 rounded-lg mb-1 transition-colors text-left ${isActive ? 'bg-blue-50 border border-blue-200' : 'hover:bg-gray-50 border border-transparent'}`}
            >
              <div className="flex items-center overflow-hidden">
                <PlayCircle className={`w-5 h-5 mr-3 flex-shrink-0 ${isActive ? 'text-blue-600' : 'text-gray-400'}`} />
                <span className={`text-sm truncate ${isActive ? 'font-medium text-blue-800' : 'text-gray-600'}`}>
                  {ts.topic}
                </span>
              </div>
              <span className={`text-xs ml-2 flex-shrink-0 ${isActive ? 'text-blue-600 font-medium' : 'text-gray-400'}`}>
                {formatTime(ts.start)}
              </span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
