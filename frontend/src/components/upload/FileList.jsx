import React, { useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { FileText, Music, Video, Trash2, CheckCircle, Loader2, AlertCircle } from 'lucide-react';
import { filesApi } from '../../api/filesApi';
import { updateFileStatus, removeFile } from '../../store/filesSlice';
import { useNavigate } from 'react-router-dom';

const getFileIcon = (type) => {
  if (type === 'pdf') return <FileText className="w-8 h-8 text-red-500" />;
  if (type === 'audio') return <Music className="w-8 h-8 text-blue-500" />;
  if (type === 'video') return <Video className="w-8 h-8 text-purple-500" />;
  return <FileText className="w-8 h-8 text-gray-500" />;
};

const getStatusBadge = (status) => {
  switch (status) {
    case 'ready':
      return <span className="flex items-center text-sm text-green-600 bg-green-100 px-2 py-1 rounded-full"><CheckCircle className="w-4 h-4 mr-1" /> Ready</span>;
    case 'processing':
    case 'pending':
      return <span className="flex items-center text-sm text-blue-600 bg-blue-100 px-2 py-1 rounded-full"><Loader2 className="w-4 h-4 mr-1 animate-spin" /> Processing</span>;
    case 'error':
      return <span className="flex items-center text-sm text-red-600 bg-red-100 px-2 py-1 rounded-full"><AlertCircle className="w-4 h-4 mr-1" /> Error</span>;
    default:
      return null;
  }
};

export default function FileList() {
  const { items: files, loading } = useSelector(state => state.files);
  const dispatch = useDispatch();
  const navigate = useNavigate();

  useEffect(() => {
    // Poll for status of pending/processing files
    const pendingFiles = files.filter(f => f.status === 'pending' || f.status === 'processing');
    if (pendingFiles.length === 0) return;

    const interval = setInterval(() => {
      pendingFiles.forEach(async (f) => {
        try {
          const res = await filesApi.getFileStatus(f.id);
          if (res.data.status !== f.status) {
            dispatch(updateFileStatus({ id: f.id, status: res.data.status, error_message: res.data.error_message }));
          }
        } catch (e) {
          console.error(e);
        }
      });
    }, 3000);

    return () => clearInterval(interval);
  }, [files, dispatch]);

  const handleDelete = async (e, id) => {
    e.stopPropagation();
    try {
      await filesApi.deleteFile(id);
      dispatch(removeFile(id));
    } catch (e) {
      alert("Failed to delete file");
    }
  };

  if (loading) return <div className="p-4 text-center">Loading files...</div>;
  if (files.length === 0) return <div className="p-4 text-center text-gray-500">No files uploaded yet.</div>;

  return (
    <div className="flex flex-col space-y-3 p-4">
      {files.map(file => (
        <div 
          key={file.id} 
          onClick={() => file.status === 'ready' ? navigate(`/chat/${file.id}`) : null}
          className={`flex items-center justify-between p-4 bg-white border rounded-xl shadow-sm transition-all ${file.status === 'ready' ? 'cursor-pointer hover:shadow-md hover:border-blue-300' : 'opacity-80'}`}
        >
          <div className="flex items-center space-x-4">
            <div className="p-2 bg-gray-50 rounded-lg">
              {getFileIcon(file.file_type)}
            </div>
            <div>
              <h4 className="font-semibold text-gray-800 truncate max-w-xs">{file.original_filename}</h4>
              <p className="text-xs text-gray-500">
                {(file.file_size_bytes / (1024 * 1024)).toFixed(2)} MB • {new Date(file.created_at).toLocaleDateString()}
              </p>
            </div>
          </div>
          
          <div className="flex items-center space-x-4">
            {getStatusBadge(file.status)}
            <button 
              onClick={(e) => handleDelete(e, file.id)}
              className="p-2 text-gray-400 hover:text-red-500 hover:bg-red-50 rounded-lg transition-colors"
            >
              <Trash2 className="w-5 h-5" />
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}
