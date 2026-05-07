import React, { useCallback, useState } from 'react';
import { UploadCloud } from 'lucide-react';
import { useDispatch } from 'react-redux';
import { filesApi } from '../../api/filesApi';
import { addFile } from '../../store/filesSlice';

export default function FileUploadZone() {
  const [isDragging, setIsDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const dispatch = useDispatch();

  const handleDrag = useCallback((e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setIsDragging(true);
    } else if (e.type === 'dragleave') {
      setIsDragging(false);
    }
  }, []);

  const handleDrop = useCallback(async (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      await handleUpload(e.dataTransfer.files[0]);
    }
  }, []);

  const handleChange = async (e) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      await handleUpload(e.target.files[0]);
    }
  };

  const handleUpload = async (file) => {
    setUploading(true);
    try {
      const response = await filesApi.uploadFile(file);
      dispatch(addFile(response.data));
    } catch (error) {
      console.error("Upload failed", error);
      alert("File upload failed. Check the console for details.");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="w-full h-full flex items-center justify-center p-6">
      <div 
        className={`w-full max-w-xl p-12 border-4 border-dashed rounded-2xl flex flex-col items-center justify-center transition-all ${
          isDragging ? 'border-blue-500 bg-blue-50' : 'border-gray-300 bg-white hover:border-gray-400 hover:bg-gray-50'
        }`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
      >
        <UploadCloud className={`w-20 h-20 mb-4 ${isDragging ? 'text-blue-500' : 'text-gray-400'}`} />
        <h3 className="text-xl font-bold text-gray-700 text-center">
          {uploading ? 'Uploading...' : 'Drag & Drop your file here'}
        </h3>
        <p className="mt-2 text-sm text-gray-500 text-center">
          Supports .pdf, .mp3, .wav, .mp4, .webm
        </p>
        
        <label className="mt-6">
          <span className={`px-6 py-3 text-white rounded-lg cursor-pointer transition-colors ${uploading ? 'bg-gray-400 cursor-not-allowed' : 'bg-blue-600 hover:bg-blue-700'}`}>
            Browse Files
          </span>
          <input 
            type="file" 
            className="hidden" 
            onChange={handleChange} 
            disabled={uploading} 
            accept=".pdf,.mp3,.wav,.m4a,.mp4,.webm"
          />
        </label>
      </div>
    </div>
  );
}
