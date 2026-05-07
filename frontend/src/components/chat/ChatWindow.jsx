import React, { useRef, useEffect } from 'react';
import ChatMessage from './ChatMessage';
import StreamingIndicator from './StreamingIndicator';

export default function ChatWindow({ messages, isStreaming, onTimestampClick }) {
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isStreaming]);

  return (
    <div className="flex-1 overflow-y-auto p-6 bg-gray-50">
      {messages.length === 0 && (
        <div className="h-full flex flex-col items-center justify-center text-gray-500">
          <p>No messages yet. Ask a question to get started!</p>
        </div>
      )}
      
      {messages.map((msg) => (
        <ChatMessage key={msg.id} message={msg} onTimestampClick={onTimestampClick} />
      ))}
      
      {isStreaming && <StreamingIndicator />}
      <div ref={bottomRef} />
    </div>
  );
}
