import React, { useState } from 'react';
import { ChevronDown, ChevronUp, FileText, Loader2 } from 'lucide-react';
import { filesApi } from '../../api/filesApi';

export default function SummaryPanel({ fileId }) {
  const [expanded, setExpanded] = useState(false);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchSummary = async () => {
    if (summary) {
      setExpanded(!expanded);
      return;
    }
    
    setLoading(true);
    setExpanded(true);
    setError(null);
    try {
      const res = await filesApi.getSummary(fileId);
      setSummary(res.data);
    } catch (e) {
      setError("Failed to generate summary");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white border rounded-xl shadow-sm overflow-hidden mb-6">
      <button 
        onClick={fetchSummary}
        className="w-full flex items-center justify-between p-4 bg-gradient-to-r from-blue-50 to-indigo-50 hover:from-blue-100 hover:to-indigo-100 transition-colors"
      >
        <div className="flex items-center text-blue-800 font-semibold">
          <FileText className="w-5 h-5 mr-2" />
          AI Summary
        </div>
        {expanded ? <ChevronUp className="w-5 h-5 text-blue-600" /> : <ChevronDown className="w-5 h-5 text-blue-600" />}
      </button>

      {expanded && (
        <div className="p-5 border-t">
          {loading && (
            <div className="flex items-center justify-center p-4 text-blue-600">
              <Loader2 className="w-6 h-6 animate-spin mr-2" />
              Generating summary...
            </div>
          )}
          
          {error && <div className="text-red-500 text-sm p-2">{error}</div>}
          
          {summary && (
            <div className="space-y-6">
              <div>
                <h4 className="text-sm font-bold text-gray-500 uppercase tracking-wider mb-2">Executive Summary</h4>
                <p className="text-gray-800 text-sm leading-relaxed">{summary.executive_summary}</p>
              </div>
              
              <div>
                <h4 className="text-sm font-bold text-gray-500 uppercase tracking-wider mb-2">Key Topics</h4>
                <div className="flex flex-wrap gap-2">
                  {summary.key_topics?.map((topic, i) => (
                    <span key={i} className="bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded-full font-medium">
                      {topic}
                    </span>
                  ))}
                </div>
              </div>
              
              {summary.chapter_breakdown && summary.chapter_breakdown.length > 0 && (
                <div>
                  <h4 className="text-sm font-bold text-gray-500 uppercase tracking-wider mb-2">Chapters</h4>
                  <ul className="space-y-3">
                    {summary.chapter_breakdown.map((ch, i) => (
                      <li key={i} className="text-sm border-l-2 border-indigo-200 pl-3">
                        <span className="font-semibold text-gray-800 block">{ch.title}</span>
                        <span className="text-gray-600">{ch.description}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
