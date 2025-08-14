// app/components/FileUpload.tsx
"use client";

import React, { useState, useRef } from 'react';
import { MdFileUpload, MdAttachFile, MdDelete, MdDownload, MdVisibility } from 'react-icons/md';
import { uploadFile } from '../config/api';

interface FileUploadProps {
  onFileUpload: (file: File) => void;
  onFileDelete?: (fileName: string) => void;
  onFileDownload?: (fileName: string) => void;
  onFilePreview?: (fileName: string) => void;
  acceptedTypes?: string[];
  maxSize?: number; // in MB
  placeholder?: string;
  className?: string;
  uploadEndpoint?: string;
}

interface UploadedFile {
  name: string;
  size: number;
  type: string;
  uploadDate: Date;
  url?: string;
  id?: string;
}

const FileUpload: React.FC<FileUploadProps> = ({
  onFileUpload,
  onFileDelete,
  onFileDownload,
  onFilePreview,
  acceptedTypes = ['.pdf', '.ppt', '.pptx', '.doc', '.docx'],
  maxSize = 50, // 50MB default
  placeholder = "Upload your pitch deck",
  className = "",
  uploadEndpoint = "/api/upload" // Default endpoint
}) => {
  const [isDragOver, setIsDragOver] = useState(false);
  const [uploadedFiles, setUploadedFiles] = useState<UploadedFile[]>([]);
  const [uploadProgress, setUploadProgress] = useState<number>(0);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    
    const files = Array.from(e.dataTransfer.files);
    if (files.length > 0) {
      handleFileUpload(files[0]);
    }
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files && files.length > 0) {
      handleFileUpload(files[0]);
    }
  };

  const handleFileUpload = async (file: File) => {
    // Validate file type
    const fileExtension = '.' + file.name.split('.').pop()?.toLowerCase();
    if (!acceptedTypes.includes(fileExtension)) {
      setUploadError(`Invalid file type. Please upload: ${acceptedTypes.join(', ')}`);
      setTimeout(() => setUploadError(null), 5000);
      return;
    }

    // Validate file size
    if (file.size > maxSize * 1024 * 1024) {
      setUploadError(`File too large. Maximum size: ${maxSize}MB`);
      setTimeout(() => setUploadError(null), 5000);
      return;
    }

    setIsUploading(true);
    setUploadProgress(0);
    setUploadError(null);

    try {
      // Simulate upload progress for better UX
      const progressInterval = setInterval(() => {
        setUploadProgress(prev => {
          if (prev >= 90) {
            clearInterval(progressInterval);
            return 90;
          }
          return prev + 10;
        });
      }, 100);

      // Make actual API call to backend
      const response = await uploadFile(uploadEndpoint, file, (progress) => {
        setUploadProgress(progress);
      });

      // Clear progress interval
      clearInterval(progressInterval);
      setUploadProgress(100);

      // Create new file object with backend response data
      const newFile: UploadedFile = {
        name: file.name,
        size: file.size,
        type: file.type,
        uploadDate: new Date(),
        url: response.fileUrl || URL.createObjectURL(file), // Use backend URL if available
        id: response.fileId || `file_${Date.now()}` // Use backend ID if available
      };

      setUploadedFiles(prev => [newFile, ...prev]);
      onFileUpload(file);
      
      // Reset progress after a moment
      setTimeout(() => setUploadProgress(0), 1000);
      
      // Clear file input
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }

      // Show success message
      setUploadError(null);

    } catch (error) {
      console.error('Upload failed:', error);
      setUploadError('Upload failed. Please try again.');
      setTimeout(() => setUploadError(null), 5000);
    } finally {
      setIsUploading(false);
    }
  };

  const handleDeleteFile = async (fileName: string) => {
    try {
      // If we have a backend delete function, call it here
      // await deleteFile(fileName);
      
      setUploadedFiles(prev => prev.filter(file => file.name !== fileName));
      if (onFileDelete) {
        onFileDelete(fileName);
      }
    } catch (error) {
      console.error('Delete failed:', error);
      setUploadError('Failed to delete file. Please try again.');
      setTimeout(() => setUploadError(null), 5000);
    }
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const formatDate = (date: Date): string => {
    const now = new Date();
    const diffTime = Math.abs(now.getTime() - date.getTime());
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    
    if (diffDays === 1) return '1 day ago';
    if (diffDays < 7) return `${diffDays} days ago`;
    if (diffDays < 30) return `${Math.ceil(diffDays / 7)} weeks ago`;
    if (diffDays < 365) return `${Math.ceil(diffDays / 30)} months ago`;
    return date.toLocaleDateString();
  };

  return (
    <div className={`space-y-4 ${className}`}>
      {/* Upload Area */}
      <div
        className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
          isDragOver 
            ? 'border-blue-500 bg-blue-50' 
            : 'border-gray-300 hover:border-gray-400'
        }`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
      >
        <MdFileUpload className="mx-auto h-12 w-12 text-gray-400 mb-4" />
        <div className="space-y-2">
          <p className="text-lg font-medium text-gray-700">{placeholder}</p>
          <p className="text-sm text-gray-500">
            Drag and drop your file here, or{' '}
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              className="text-blue-600 hover:text-blue-700 font-medium"
            >
              browse files
            </button>
          </p>
          <p className="text-xs text-gray-400">
            Accepted formats: {acceptedTypes.join(', ')} • Max size: {maxSize}MB
          </p>
        </div>
        
        <input
          ref={fileInputRef}
          type="file"
          accept={acceptedTypes.join(',')}
          onChange={handleFileSelect}
          className="hidden"
        />
      </div>

      {/* Error Message */}
      {uploadError && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <p className="text-red-700 text-sm">{uploadError}</p>
        </div>
      )}

      {/* Upload Progress */}
      {isUploading && (
        <div className="bg-blue-50 p-4 rounded-lg">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-medium text-blue-700">Uploading...</span>
            <span className="text-sm text-blue-600">{uploadProgress}%</span>
          </div>
          <div className="w-full bg-blue-200 rounded-full h-2">
            <div 
              className="bg-blue-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${uploadProgress}%` }}
            ></div>
          </div>
        </div>
      )}

      {/* Uploaded Files */}
      {uploadedFiles.length > 0 && (
        <div className="space-y-3">
          <h3 className="font-medium text-gray-800">Uploaded Files</h3>
          {uploadedFiles.map((file, index) => (
            <div key={index} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
              <div className="flex items-center gap-3">
                <MdAttachFile className="text-2xl text-blue-500" />
                <div>
                  <p className="font-medium text-gray-800">{file.name}</p>
                  <p className="text-sm text-gray-500">
                    {formatFileSize(file.size)} • {formatDate(file.uploadDate)}
                  </p>
                </div>
              </div>
              <div className="flex gap-2">
                {onFilePreview && (
                  <button
                    onClick={() => onFilePreview(file.name)}
                    className="p-2 text-gray-600 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
                    title="Preview"
                  >
                    <MdVisibility className="text-lg" />
                  </button>
                )}
                {onFileDownload && (
                  <button
                    onClick={() => onFileDownload(file.name)}
                    className="p-2 text-gray-600 hover:text-green-600 hover:bg-green-50 rounded-lg transition-colors"
                    title="Download"
                  >
                    <MdDownload className="text-lg" />
                  </button>
                )}
                <button
                  onClick={() => handleDeleteFile(file.name)}
                  className="p-2 text-gray-600 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                  title="Delete"
                >
                  <MdDelete className="text-lg" />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default FileUpload;
