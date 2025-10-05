import React, { useState, useRef } from 'react';
import styled from 'styled-components';
import { Paper } from '../types';

const PhotoVideoContainer = styled.div`
  display: flex;
  flex-direction: column;
  gap: 1rem;
`;

const UploadSection = styled.div`
  border: 2px dashed #d1d5db;
  border-radius: 8px;
  padding: 2rem;
  text-align: center;
  background: #f9fafb;
  transition: all 0.2s ease;
  cursor: pointer;
  
  &:hover {
    border-color: #2563eb;
    background: #eff6ff;
  }
  
  &.dragover {
    border-color: #2563eb;
    background: #dbeafe;
  }
`;

const UploadIcon = styled.div`
  font-size: 3rem;
  margin-bottom: 1rem;
  color: #6b7280;
`;

const UploadText = styled.div`
  color: #374151;
  margin-bottom: 0.5rem;
  font-weight: 500;
`;

const UploadSubtext = styled.div`
  color: #6b7280;
  font-size: 0.875rem;
`;

const FileList = styled.div`
  margin-top: 1rem;
  max-height: 200px;
  overflow-y: auto;
`;

const FileItem = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.5rem;
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 4px;
  margin-bottom: 0.5rem;
`;

const FileName = styled.span`
  font-size: 0.875rem;
  color: #374151;
  flex: 1;
  margin-left: 0.5rem;
`;

const FileSize = styled.span`
  font-size: 0.75rem;
  color: #6b7280;
`;

const RemoveButton = styled.button`
  background: #ef4444;
  border: none;
  border-radius: 4px;
  color: white;
  padding: 0.25rem 0.5rem;
  font-size: 0.75rem;
  cursor: pointer;
  margin-left: 0.5rem;
  
  &:hover {
    background: #dc2626;
  }
`;

const GenerateButton = styled.button`
  background: #10b981;
  border: none;
  border-radius: 6px;
  color: white;
  padding: 1rem 2rem;
  font-weight: 600;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.2s ease;
  width: 100%;
  margin-top: 1rem;
  
  &:hover:not(:disabled) {
    background: #059669;
    transform: translateY(-1px);
    box-shadow: 0 4px 8px rgba(16, 185, 129, 0.3);
  }
  
  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
    box-shadow: none;
  }
`;

const ProgressBar = styled.div`
  width: 100%;
  height: 4px;
  background: #e5e7eb;
  border-radius: 2px;
  overflow: hidden;
  margin-top: 1rem;
`;

const ProgressFill = styled.div<{ progress: number }>`
  height: 100%;
  background: linear-gradient(90deg, #10b981, #059669);
  border-radius: 2px;
  transition: width 0.3s ease;
  width: ${props => props.progress}%;
`;

const StatusText = styled.div`
  text-align: center;
  margin-top: 1rem;
  font-size: 0.875rem;
  color: #6b7280;
`;

const HiddenInput = styled.input`
  display: none;
`;

const InfoBox = styled.div`
  background: #eff6ff;
  border: 1px solid #bfdbfe;
  border-radius: 6px;
  padding: 1rem;
  margin-bottom: 1rem;
`;

const InfoTitle = styled.div`
  font-weight: 600;
  color: #1e40af;
  margin-bottom: 0.5rem;
`;

const InfoText = styled.div`
  font-size: 0.875rem;
  color: #3730a3;
  line-height: 1.5;
`;

const ButtonContainer = styled.div`
  display: flex;
  gap: 1rem;
  margin-top: 1rem;
`;

const SecondaryButton = styled.button`
  background: #6b7280;
  border: none;
  border-radius: 6px;
  color: white;
  padding: 1rem 2rem;
  font-weight: 600;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.2s ease;
  flex: 1;
  
  &:hover:not(:disabled) {
    background: #4b5563;
  }
  
  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }
`;

interface PhotoVideoGeneratorProps {
  selectedPapers: Paper[];
  onClose?: () => void;
}

const PhotoVideoGenerator: React.FC<PhotoVideoGeneratorProps> = ({ 
  selectedPapers,
  onClose 
}) => {
  const [files, setFiles] = useState<File[]>([]);
  const [generating, setGenerating] = useState(false);
  const [progress, setProgress] = useState(0);
  const [statusMessage, setStatusMessage] = useState('');
  const [dragOver, setDragOver] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileSelect = (selectedFiles: FileList | null) => {
    if (!selectedFiles) return;
    
    const newFiles = Array.from(selectedFiles).filter(file => {
      // Validate file types
      const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/bmp', 'image/tiff', 'image/webp'];
      return validTypes.includes(file.type) && file.size < 10 * 1024 * 1024; // 10MB limit
    });
    
    setFiles(prev => [...prev, ...newFiles]);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    handleFileSelect(e.dataTransfer.files);
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(true);
  };

  const handleDragLeave = () => {
    setDragOver(false);
  };

  const removeFile = (index: number) => {
    setFiles(files.filter((_, i) => i !== index));
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const generatePhotoVideo = async () => {
    if (files.length === 0 || selectedPapers.length === 0) {
      alert('Please select papers and upload images first');
      return;
    }

    setGenerating(true);
    setProgress(0);
    setStatusMessage('Preparing video generation...');

    try {
      // Create form data
      const formData = new FormData();
      
      // Add paper data
      const paperData = {
        title: selectedPapers.map(p => p.title).join(', '),
        abstract: selectedPapers.map(p => p.abstract).join('\n\n'),
        authors: selectedPapers.flatMap(p => p.authors),
        keywords: selectedPapers.flatMap(p => p.keywords || [])
      };
      
      formData.append('paper_data', JSON.stringify(paperData));
      
      // Add image files
      files.forEach((file, index) => {
        formData.append('files[]', file, file.name);
      });

      setStatusMessage('Uploading images and generating script...');
      setProgress(25);

      // Make request to photo video endpoint
      const response = await fetch('http://localhost:5001/api/generate_photo_video', {
        method: 'POST',
        body: formData
      });

      setProgress(50);
      setStatusMessage('Creating animated video with your photos...');

      if (response.ok) {
        setProgress(75);
        setStatusMessage('Finalizing video...');
        
        // Handle file download
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${selectedPapers[0].title.slice(0, 30)}_photo_video.mp4`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        
        setProgress(100);
        setStatusMessage('Video generated successfully! ✅');
        
        setTimeout(() => {
          setStatusMessage('');
          setProgress(0);
        }, 3000);
      } else {
        const errorData = await response.json().catch(() => ({ error: 'Unknown error' }));
        throw new Error(errorData.error || 'Failed to generate video');
      }
    } catch (error) {
      console.error('Photo video generation error:', error);
      setStatusMessage(`Error: ${error instanceof Error ? error.message : 'Unknown error'}`);
      setProgress(0);
    } finally {
      setGenerating(false);
    }
  };

  const generateRegularVideo = async () => {
    if (selectedPapers.length === 0) {
      alert('Please select papers first');
      return;
    }

    setGenerating(true);
    setStatusMessage('Generating animated video...');
    setProgress(0);

    try {
      const response = await fetch('http://localhost:5001/api/generate_video', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          paper: {
            title: selectedPapers.map(p => p.title).join(', '),
            abstract: selectedPapers.map(p => p.abstract).join('\n\n'),
            authors: selectedPapers.flatMap(p => p.authors)
          }
        }),
      });

      if (response.ok) {
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${selectedPapers[0].title.slice(0, 30)}_animated_video.mp4`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        
        setStatusMessage('Video generated successfully! ✅');
      } else {
        const errorData = await response.json().catch(() => ({ error: 'Unknown error' }));
        throw new Error(errorData.error || 'Failed to generate video');
      }
    } catch (error) {
      console.error('Video generation error:', error);
      setStatusMessage(`Error: ${error instanceof Error ? error.message : 'Unknown error'}`);
    } finally {
      setGenerating(false);
      setProgress(0);
    }
  };

  return (
    <PhotoVideoContainer>
      <InfoBox>
        <InfoTitle>🎬 Professional Video Generation</InfoTitle>
        <InfoText>
          Upload your own photos to create professional animated explainer videos! 
          The system will automatically match your images to script content and apply 
          cinematic effects like Ken Burns, zoom, and pan animations.
        </InfoText>
      </InfoBox>

      <UploadSection
        className={dragOver ? 'dragover' : ''}
        onDrop={handleDrop}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onClick={() => fileInputRef.current?.click()}
      >
        <UploadIcon>📸</UploadIcon>
        <UploadText>
          {files.length === 0 ? 'Drop images here or click to select' : `${files.length} images selected`}
        </UploadText>
        <UploadSubtext>
          Supports JPG, PNG, BMP, TIFF, WebP • Max 10MB per image
        </UploadSubtext>
      </UploadSection>

      <HiddenInput
        ref={fileInputRef}
        type="file"
        multiple
        accept="image/*"
        onChange={(e) => handleFileSelect(e.target.files)}
      />

      {files.length > 0 && (
        <FileList>
          {files.map((file, index) => (
            <FileItem key={index}>
              <span>🖼️</span>
              <FileName>{file.name}</FileName>
              <FileSize>{formatFileSize(file.size)}</FileSize>
              <RemoveButton onClick={() => removeFile(index)}>
                Remove
              </RemoveButton>
            </FileItem>
          ))}
        </FileList>
      )}

      <ButtonContainer>
        <GenerateButton
          onClick={generatePhotoVideo}
          disabled={generating || files.length === 0 || selectedPapers.length === 0}
        >
          {generating ? '🎬 Creating Photo Video...' : '🎬 Generate Photo Video'}
        </GenerateButton>
        
        <SecondaryButton
          onClick={generateRegularVideo}
          disabled={generating || selectedPapers.length === 0}
        >
          {generating ? '⏳ Generating...' : '🎨 Generate Animated Video'}
        </SecondaryButton>
      </ButtonContainer>

      {generating && (
        <>
          <ProgressBar>
            <ProgressFill progress={progress} />
          </ProgressBar>
          <StatusText>{statusMessage}</StatusText>
        </>
      )}

      {statusMessage && !generating && (
        <StatusText>{statusMessage}</StatusText>
      )}
    </PhotoVideoContainer>
  );
};

export default PhotoVideoGenerator;
