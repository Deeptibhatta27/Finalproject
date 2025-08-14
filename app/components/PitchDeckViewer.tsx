// app/components/PitchDeckViewer.tsx
"use client";

import React, { useState, useEffect } from 'react';
import { MdClose, MdDownload, MdFullscreen, MdZoomIn, MdZoomOut, MdRotate90DegreesCcw } from 'react-icons/md';

interface PitchDeckViewerProps {
  isOpen: boolean;
  onClose: () => void;
  file: {
    name: string;
    url: string;
    type: string;
    size: string;
  } | null;
}

const PitchDeckViewer: React.FC<PitchDeckViewerProps> = ({ isOpen, onClose, file }) => {
  const [zoom, setZoom] = useState(1);
  const [rotation, setRotation] = useState(0);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (file) {
      setLoading(true);
      setError(null);
      setZoom(1);
      setRotation(0);
    }
  }, [file]);

  const handleZoomIn = () => setZoom(prev => Math.min(prev + 0.2, 3));
  const handleZoomOut = () => setZoom(prev => Math.max(prev - 0.2, 0.5));
  const handleRotate = () => setRotation(prev => (prev + 90) % 360);
  const handleReset = () => {
    setZoom(1);
    setRotation(0);
  };

  const toggleFullscreen = () => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen();
      setIsFullscreen(true);
    } else {
      document.exitFullscreen();
      setIsFullscreen(false);
    }
  };

  const handleDownload = () => {
    if (file) {
      const link = document.createElement('a');
      link.href = file.url;
      link.download = file.name;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    }
  };

  const renderFileContent = () => {
    if (!file) return null;

    const fileExtension = file.name.split('.').pop()?.toLowerCase();
    const isPDF = fileExtension === 'pdf';
    const isImage = ['jpg', 'jpeg', 'png', 'gif', 'webp'].includes(fileExtension || '');
    const isDocument = ['doc', 'docx', 'ppt', 'pptx'].includes(fileExtension || '');

    if (isPDF) {
      return (
        <iframe
          src={`${file.url}#toolbar=0&navpanes=0&scrollbar=0`}
          className="w-full h-full border-0"
          onLoad={() => setLoading(false)}
          onError={() => setError('Failed to load PDF')}
        />
      );
    }

    if (isImage) {
      return (
        <img
          src={file.url}
          alt={file.name}
          className="max-w-full max-h-full object-contain"
          style={{
            transform: `scale(${zoom}) rotate(${rotation}deg)`,
            transition: 'transform 0.2s ease-in-out'
          }}
          onLoad={() => setLoading(false)}
          onError={() => setError('Failed to load image')}
        />
      );
    }

    if (isDocument) {
      return (
        <div className="flex items-center justify-center h-full">
          <div className="text-center">
            <div className="text-6xl text-gray-400 mb-4">
              {fileExtension === 'doc' || fileExtension === 'docx' ? '📄' : '📊'}
            </div>
            <p className="text-lg text-gray-600 mb-2">{file.name}</p>
            <p className="text-sm text-gray-500 mb-4">
              {file.size} • {fileExtension?.toUpperCase()} Document
            </p>
            <p className="text-gray-400">
              Preview not available for this file type.
              <br />
              Please download to view.
            </p>
            <button
              onClick={handleDownload}
              className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              Download File
            </button>
          </div>
        </div>
      );
    }

    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-center">
          <div className="text-6xl text-gray-400 mb-4">📁</div>
          <p className="text-lg text-gray-600 mb-2">{file.name}</p>
          <p className="text-sm text-gray-500 mb-4">
            {file.size} • {fileExtension?.toUpperCase()} File
          </p>
          <p className="text-gray-400">
            Preview not available for this file type.
            <br />
            Please download to view.
          </p>
          <button
            onClick={handleDownload}
            className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            Download File
          </button>
        </div>
      </div>
    );
  };

  if (!isOpen || !file) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-90 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-xl shadow-2xl w-full max-w-6xl h-full max-h-[90vh] flex flex-col">
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-gray-200">
          <div className="flex items-center gap-3">
            <h2 className="text-lg font-semibold text-gray-800">{file.name}</h2>
            <span className="text-sm text-gray-500">({file.size})</span>
          </div>
          
          <div className="flex items-center gap-2">
            {/* Zoom Controls */}
            <div className="flex items-center gap-1 bg-gray-100 rounded-lg p-1">
              <button
                onClick={handleZoomOut}
                className="p-2 hover:bg-gray-200 rounded transition-colors"
                title="Zoom Out"
              >
                <MdZoomOut className="text-lg" />
              </button>
              <span className="px-2 text-sm font-medium min-w-[3rem] text-center">
                {Math.round(zoom * 100)}%
              </span>
              <button
                onClick={handleZoomIn}
                className="p-2 hover:bg-gray-200 rounded transition-colors"
                title="Zoom In"
              >
                <MdZoomIn className="text-lg" />
              </button>
            </div>

            {/* Rotation Control */}
            <button
              onClick={handleRotate}
              className="p-2 hover:bg-gray-100 rounded transition-colors"
              title="Rotate"
            >
              <MdRotate90DegreesCcw className="text-lg" />
            </button>

            {/* Reset View */}
            <button
              onClick={handleReset}
              className="px-3 py-1 text-sm bg-gray-100 hover:bg-gray-200 rounded transition-colors"
              title="Reset View"
            >
              Reset
            </button>

            {/* Fullscreen */}
            <button
              onClick={toggleFullscreen}
              className="p-2 hover:bg-gray-100 rounded transition-colors"
              title="Toggle Fullscreen"
            >
              <MdFullscreen className="text-lg" />
            </button>

            {/* Download */}
            <button
              onClick={handleDownload}
              className="p-2 hover:bg-gray-100 rounded transition-colors"
              title="Download"
            >
              <MdDownload className="text-lg" />
            </button>

            {/* Close */}
            <button
              onClick={onClose}
              className="p-2 hover:bg-gray-100 rounded transition-colors"
              title="Close"
            >
              <MdClose className="text-lg" />
            </button>
          </div>
        </div>

        {/* Content */}
        <div className="flex-1 relative overflow-hidden">
          {loading && (
            <div className="absolute inset-0 flex items-center justify-center bg-gray-50">
              <div className="text-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
                <p className="text-gray-600">Loading {file.name}...</p>
              </div>
            </div>
          )}

          {error && (
            <div className="absolute inset-0 flex items-center justify-center bg-gray-50">
              <div className="text-center">
                <div className="text-6xl text-red-400 mb-4">⚠️</div>
                <p className="text-lg text-gray-800 mb-2">Error Loading File</p>
                <p className="text-gray-600 mb-4">{error}</p>
                <button
                  onClick={handleDownload}
                  className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                >
                  Download Instead
                </button>
              </div>
            </div>
          )}

          <div className="w-full h-full flex items-center justify-center">
            {renderFileContent()}
          </div>
        </div>
      </div>
    </div>
  );
};

export default PitchDeckViewer;
