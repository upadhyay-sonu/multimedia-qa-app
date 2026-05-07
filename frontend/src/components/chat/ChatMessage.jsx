import React from 'react';
import { Bot, User, Clock } from 'lucide-react';
import { formatTime } from '../../utils/formatters';

export default function ChatMessage({ message, onTimestampClick }) {
  const isUser = message.role === 'user';

  return (
    <div className={`flex w-full mb-6 ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div className={`flex max-w-[80%] ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
        
        {/* Avatar */}
        <div className={`flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center ${isUser ? 'bg-blue-600 ml-3' : 'bg-gray-800 mr-3'}`}>
          {isUser ? <User className="w-6 h-6 text-white" /> : <Bot className="w-6 h-6 text-white" />}
        </div>
        
        {/* Bubble */}
        <div className={`flex flex-col ${isUser ? 'items-end' : 'items-start'}`}>
          <div className={`px-5 py-3 rounded-2xl ${isUser ? 'bg-blue-600 text-white rounded-tr-sm' : 'bg-white border text-gray-800 rounded-tl-sm shadow-sm'}`}>
            <div className="whitespace-pre-wrap">{message.content}</div>
          </div>
          
          {/* Sources and Timestamps for Assistant */}
          {!isUser && (message.sources?.length > 0 || message.timestamps?.length > 0) && (
            <div className="mt-2 w-full bg-gray-50 border rounded-lg p-3 text-sm">
              <h5 className="font-semibold text-gray-700 mb-2">Sources</h5>
              
              {message.timestamps && message.timestamps.length > 0 && (
                <div className="flex flex-wrap gap-2 mb-3">
                  {message.timestamps.map((ts, idx) => (
                    <button 
                      key={idx}
                      onClick={() => onTimestampClick && onTimestampClick(ts.start)}
                      className="flex items-center text-xs bg-blue-100 text-blue-700 px-2 py-1 rounded hover:bg-blue-200 transition"
                    >
                      <Clock className="w-3 h-3 mr-1" />
                      {formatTime(ts.start)} - {ts.topic}
                    </button>
                  ))}
                </div>
              )}
              
              {message.sources && message.sources.map((src, idx) => (
                <div key={idx} className="text-xs text-gray-600 border-l-2 border-gray-300 pl-2 mb-2">
                  <span className="font-medium text-gray-800 mr-2">
                    {src.page ? `Page ${src.page}` : `Time: ${formatTime(src.start)}`}
                  </span>
                  "{src.text}"
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
