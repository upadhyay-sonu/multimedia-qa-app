import React, { useEffect } from 'react';
import { useDispatch } from 'react-redux';
import { fetchFiles } from '../store/filesSlice';
import { logout } from '../store/authSlice';
import FileUploadZone from '../components/upload/FileUploadZone';
import FileList from '../components/upload/FileList';
import { LogOut } from 'lucide-react';

export default function DashboardPage() {
  const dispatch = useDispatch();

  useEffect(() => {
    dispatch(fetchFiles());
  }, [dispatch]);

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      {/* Top Navbar */}
      <header className="bg-white border-b px-6 py-4 flex items-center justify-between shadow-sm">
        <h1 className="text-2xl font-bold text-gray-800">Multimedia QA Dashboard</h1>
        <button 
          onClick={() => dispatch(logout())}
          className="flex items-center text-gray-600 hover:text-red-600 font-medium"
        >
          <LogOut className="w-5 h-5 mr-2" />
          Sign Out
        </button>
      </header>

      {/* Main Content */}
      <main className="flex-1 flex overflow-hidden">
        {/* Left Sidebar: File List */}
        <div className="w-1/3 min-w-[350px] bg-white border-r overflow-y-auto">
          <div className="p-4 border-b bg-gray-50 sticky top-0 z-10">
            <h2 className="text-lg font-semibold text-gray-700">Your Files</h2>
          </div>
          <FileList />
        </div>

        {/* Right Panel: Upload Zone */}
        <div className="flex-1 bg-gray-50">
          <FileUploadZone />
        </div>
      </main>
    </div>
  );
}
