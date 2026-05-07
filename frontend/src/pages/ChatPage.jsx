import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useSelector } from 'react-redux';
import { ArrowLeft, FileText, Music, Video } from 'lucide-react';
import { useStreamingChat } from '../hooks/useStreamingChat';
import { useMediaPlayer } from '../hooks/useMediaPlayer';
import ChatWindow from '../components/chat/ChatWindow';
import ChatInput from '../components/chat/ChatInput';
import SummaryPanel from '../components/summary/SummaryPanel';
import MediaPlayer from '../components/media/MediaPlayer';
import TimestampList from '../components/media/TimestampList';

export default function ChatPage() {
  const { fileId } = useParams();
  const navigate = useNavigate();
  const file = useSelector(state => state.files.items.find(f => f.id === fileId));
  
  const [fileUrl, setFileUrl] = useState('');
  
  const { messages, sendMessage, isStreaming } = useStreamingChat(fileId);
  const playerHook = useMediaPlayer();

  useEffect(() => {
    // If not found in redux state (e.g. direct nav), could fetch. For simplicity, just check state.
    if (!file) {
      navigate('/dashboard');
      return;
    }
    
    if (file.file_type !== 'pdf') {
      // Assuming backend serves static files or we have a stream endpoint
      // To keep it simple, we use a placeholder or proxy via API if implemented
      // Note: Full implementation would require a backend static mount for files
      setFileUrl(`/api/v1/files/${fileId}/download`); // Example endpoint for media
    }
  }, [file, fileId, navigate]);

  if (!file) return null;

  const handleTimestampClick = (time) => {
    if (file.file_type !== 'pdf') {
      playerHook.seekTo(time);
    }
  };

  const hasMedia = file.file_type === 'audio' || file.file_type === 'video';

  return (
    <div className="h-screen flex flex-col bg-gray-50 overflow-hidden">
      {/* Top Navbar */}
      <header className="bg-white border-b px-6 py-4 flex items-center shadow-sm z-10 shrink-0">
        <button 
          onClick={() => navigate('/dashboard')}
          className="mr-4 p-2 text-gray-500 hover:bg-gray-100 rounded-full transition"
        >
          <ArrowLeft className="w-5 h-5" />
        </button>
        <div className="flex items-center">
          {file.file_type === 'pdf' ? <FileText className="w-6 h-6 text-red-500 mr-2" /> :
           file.file_type === 'audio' ? <Music className="w-6 h-6 text-blue-500 mr-2" /> :
           <Video className="w-6 h-6 text-purple-500 mr-2" />}
          <h2 className="text-xl font-semibold text-gray-800">{file.original_filename}</h2>
        </div>
      </header>

      {/* Main Layout */}
      <div className="flex-1 flex overflow-hidden">
        {/* Chat Section (Left/Main) */}
        <div className="flex-1 flex flex-col border-r bg-white relative">
          <ChatWindow 
            messages={messages} 
            isStreaming={isStreaming} 
            onTimestampClick={handleTimestampClick} 
          />
          <ChatInput 
            onSendMessage={sendMessage} 
            disabled={isStreaming} 
          />
        </div>

        {/* Sidebar Section (Right) */}
        <div className="w-[400px] flex-shrink-0 bg-gray-50 p-6 overflow-y-auto hidden lg:flex flex-col">
          <SummaryPanel fileId={fileId} />
          
          {hasMedia && (
            <div className="space-y-6">
              <MediaPlayer fileUrl={fileUrl} fileType={file.file_type} playerHook={playerHook} />
              
              {/* Extract all unique timestamps from AI messages for the right panel */}
              {messages.some(m => m.timestamps?.length > 0) && (
                <TimestampList 
                  timestamps={messages.flatMap(m => m.timestamps || []).filter((v,i,a)=>a.findIndex(t=>(t.start===v.start))===i)}
                  onTimestampClick={handleTimestampClick}
                  currentTime={playerHook.currentTime}
                />
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
