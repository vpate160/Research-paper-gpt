import React, { useState } from 'react';
import styled from 'styled-components';
import { Paper, AudioSummary, VideoScript } from '../types';

const ResultsContainer = styled.div`
  background: transparent;
  max-height: 600px;
  overflow-y: auto;
`;

const PaperCard = styled.div<{ selected: boolean }>`
  background: ${props => props.selected ? '#e3f2fd' : 'white'};
  border: 2px solid ${props => props.selected ? '#2196f3' : '#e0e0e0'};
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 12px;
  cursor: pointer;
  transition: all 0.2s ease;

  &:hover {
    border-color: #2196f3;
    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  }
`;

const PaperTitle = styled.h3`
  color: #1976d2;
  margin-bottom: 8px;
  font-size: 1.1rem;
  line-height: 1.4;
  font-weight: 600;
  cursor: pointer;
  text-decoration: underline;
  
  &:hover {
    color: #1565c0;
  }
`;

const PaperMeta = styled.div`
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 8px;
  font-size: 0.9rem;
  color: #666;
`;

const PaperAbstract = styled.p`
  color: #444;
  line-height: 1.5;
  margin-bottom: 12px;
  font-size: 0.95rem;
`;

const Keywords = styled.div`
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  margin-bottom: 12px;
`;

const Keyword = styled.span`
  background: #f0f0f0;
  color: #333;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 0.8rem;
`;

const ActionButtons = styled.div`
  display: flex;
  gap: 8px;
  margin-top: 8px;
`;

const ActionButton = styled.button<{ variant?: 'primary' | 'secondary' }>`
  background: ${props => props.variant === 'primary' ? '#2196f3' : '#f5f5f5'};
  color: ${props => props.variant === 'primary' ? 'white' : '#333'};
  border: 1px solid ${props => props.variant === 'primary' ? '#2196f3' : '#ddd'};
  padding: 6px 12px;
  border-radius: 4px;
  font-size: 0.85rem;
  cursor: pointer;
  transition: all 0.2s ease;

  &:hover:not(:disabled) {
    opacity: 0.8;
  }

  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
`;

const GenerateGraphButton = styled.button<{ disabled: boolean }>`
  background: #4caf50;
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  margin-top: 16px;
  width: 100%;
  cursor: ${props => props.disabled ? 'not-allowed' : 'pointer'};
  opacity: ${props => props.disabled ? 0.5 : 1};
  transition: all 0.2s ease;

  &:hover:not(:disabled) {
    background: #45a049;
  }
`;

// Simple modal styling
const ModalOverlay = styled.div`
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
`;

const ModalContent = styled.div`
  background: white;
  border-radius: 8px;
  padding: 24px;
  max-width: 600px;
  max-height: 80vh;
  overflow-y: auto;
  margin: 20px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.3);
`;

const ModalTitle = styled.h3`
  margin-bottom: 16px;
  color: #333;
  font-weight: 600;
`;

const CloseButton = styled.button`
  background: #f5f5f5;
  border: 1px solid #ddd;
  color: #333;
  padding: 8px 16px;
  border-radius: 4px;
  cursor: pointer;
  float: right;
  margin-top: 16px;

  &:hover {
    background: #e0e0e0;
  }
`;

interface PaperResultsProps {
  papers: Paper[];
  selectedPapers: Paper[];
  onPaperSelect: (paper: Paper) => void;
  onGenerateKnowledgeGraph: () => void;
}

const PaperResults: React.FC<PaperResultsProps> = ({ 
  papers, 
  selectedPapers, 
  onPaperSelect,
  onGenerateKnowledgeGraph 
}) => {
  const [audioSummary, setAudioSummary] = useState<AudioSummary | null>(null);
  const [videoScript, setVideoScript] = useState<VideoScript | null>(null);
  const [modalOpen, setModalOpen] = useState<'audio' | 'video' | 'voices' | null>(null);
  const [loadingAudio, setLoadingAudio] = useState(false);
  const [loadingVideo, setLoadingVideo] = useState(false);
  const [availableVoices, setAvailableVoices] = useState<any>(null);
  const [selectedVoice, setSelectedVoice] = useState('kore');

  const handleTitleClick = (paper: Paper, event: React.MouseEvent) => {
    event.stopPropagation();
    const url = paper.url || paper.link;
    if (url) {
      window.open(url, '_blank', 'noopener,noreferrer');
    } else {
      // Fallback: search Google Scholar
      const searchQuery = encodeURIComponent(paper.title);
      window.open(`https://scholar.google.com/scholar?q=${searchQuery}`, '_blank', 'noopener,noreferrer');
    }
  };

  const handleShowVoiceSelection = async (paper: Paper) => {
    try {
      // Fetch available voices
      const voicesResponse = await fetch('http://localhost:5001/api/voices');
      if (voicesResponse.ok) {
        const voicesData = await voicesResponse.json();
        setAvailableVoices({ ...voicesData.voices, paper });
        setModalOpen('voices');
      } else {
        // Fallback to direct audio generation
        handleGenerateAudioSummary(paper);
      }
    } catch (error) {
      console.error('Failed to fetch voices:', error);
      handleGenerateAudioSummary(paper);
    }
  };

  const handleGenerateAudioSummary = async (paper: Paper, voicePersona: string = selectedVoice) => {
    setLoadingAudio(true);
    try {
      // Generate summary first
      const summaryResponse = await fetch('http://localhost:5001/api/generate_summary', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          abstract: paper.abstract,
          title: paper.title 
        }),
      });
      
      if (!summaryResponse.ok) throw new Error('Failed to generate summary');
      const summaryData = await summaryResponse.json();
      
      // Generate premium Gemini TTS audio with selected voice
      const audioResponse = await fetch('http://localhost:5001/api/generate_audio', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          text: summaryData.summary,
          voice: voicePersona,
          title: paper.title
        }),
      });
      
      if (audioResponse.ok) {
        const audioBlob = await audioResponse.blob();
        const audioUrl = URL.createObjectURL(audioBlob);
        setAudioSummary({ 
          text: summaryData.summary, 
          audioUrl,
          voice: voicePersona,
          title: paper.title
        });
        setModalOpen('audio');
      } else {
        throw new Error('Failed to generate premium audio');
      }
    } catch (error) {
      console.error('Failed to generate audio summary:', error);
      alert('Failed to generate audio summary. Please try again.');
    }
    setLoadingAudio(false);
  };

  const handleGenerateVideoScript = async (paper: Paper) => {
    setLoadingVideo(true);
    try {
      const response = await fetch('http://localhost:5001/api/generate_video', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ paper }),
      });
      
      if (!response.ok) throw new Error('Failed to generate video');
      
      // Handle video file download
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `${paper.title.slice(0, 50)}_explainer.mp4`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
      
      alert('Video generated and downloaded successfully! 🎥');
      
    } catch (error) {
      console.error('Failed to generate video:', error);
      alert('Failed to generate video. Please try again.');
    }
    setLoadingVideo(false);
  };

  const closeModal = () => {
    setModalOpen(null);
    setAudioSummary(null);
    setVideoScript(null);
  };

  return (
    <ResultsContainer>
      {papers.map((paper) => {
        const isSelected = selectedPapers.find(p => p.id === paper.id);
        return (
          <PaperCard
            key={paper.id}
            selected={!!isSelected}
            onClick={() => onPaperSelect(paper)}
          >
            <PaperTitle onClick={(e) => handleTitleClick(paper, e)}>
              {paper.title}
            </PaperTitle>
            
            <PaperMeta>
              <span>👥 {paper.authors.join(', ')}</span>
              <span>📅 {paper.year}</span>
              <span>📊 {paper.citations.toLocaleString()} citations</span>
            </PaperMeta>
            
            <PaperAbstract>{paper.abstract}</PaperAbstract>
            
            <Keywords>
              {paper.keywords.map((keyword, index) => (
                <Keyword key={index}>{keyword}</Keyword>
              ))}
            </Keywords>

            <ActionButtons>
              <ActionButton
                variant="primary"
                onClick={(e) => {
                  e.stopPropagation();
                  handleShowVoiceSelection(paper);
                }}
                disabled={loadingAudio}
              >
                {loadingAudio ? '🔄 Generating Premium Audio...' : '�️ Premium Voice Summary'}
              </ActionButton>
              
              <ActionButton
                onClick={(e) => {
                  e.stopPropagation();
                  handleGenerateVideoScript(paper);
                }}
                disabled={loadingVideo}
              >
                {loadingVideo ? '🔄 Generating...' : '🎬 Generate Video'}
              </ActionButton>
            </ActionButtons>
          </PaperCard>
        );
      })}

      {selectedPapers.length > 0 && (
        <GenerateGraphButton
          onClick={onGenerateKnowledgeGraph}
          disabled={selectedPapers.length === 0}
        >
          🌐 Generate Knowledge Graph ({selectedPapers.length} papers)
        </GenerateGraphButton>
      )}

      {/* Voice Selection Modal */}
      {modalOpen === 'voices' && availableVoices && (
        <ModalOverlay onClick={closeModal}>
          <ModalContent onClick={(e) => e.stopPropagation()}>
            <ModalTitle>🎙️ Choose Your Premium Voice</ModalTitle>
            <p style={{ marginBottom: '16px', color: '#666' }}>
              Select a voice persona for your AI-generated summary:
            </p>
            <div style={{ display: 'grid', gap: '12px', marginBottom: '16px' }}>
              {Object.entries(availableVoices).filter(([key]) => key !== 'paper').map(([key, voice]: [string, any]) => (
                <div
                  key={key}
                  onClick={() => {
                    setSelectedVoice(key);
                    setModalOpen(null);
                    handleGenerateAudioSummary(availableVoices.paper, key);
                  }}
                  style={{
                    padding: '12px',
                    border: selectedVoice === key ? '2px solid #2196f3' : '1px solid #ddd',
                    borderRadius: '8px',
                    cursor: 'pointer',
                    backgroundColor: selectedVoice === key ? '#f3f8ff' : 'white',
                    transition: 'all 0.2s ease'
                  }}
                >
                  <div style={{ fontWeight: 'bold', marginBottom: '4px' }}>
                    🎤 {voice.name}
                  </div>
                  <div style={{ fontSize: '0.9rem', color: '#666', marginBottom: '4px' }}>
                    {voice.description}
                  </div>
                  <div style={{ fontSize: '0.8rem', color: '#888' }}>
                    Best for: {voice.best_for}
                  </div>
                </div>
              ))}
            </div>
            <CloseButton onClick={closeModal}>Cancel</CloseButton>
          </ModalContent>
        </ModalOverlay>
      )}

      {/* Audio Summary Modal */}
      {modalOpen === 'audio' && audioSummary && (
        <ModalOverlay onClick={closeModal}>
          <ModalContent onClick={(e) => e.stopPropagation()}>
            <ModalTitle>�️ Premium AI Voice Summary</ModalTitle>
            {audioSummary.voice && (
              <div style={{ marginBottom: '8px', fontSize: '0.9rem', color: '#666' }}>
                Voice: <strong>{audioSummary.voice.charAt(0).toUpperCase() + audioSummary.voice.slice(1)}</strong>
                {audioSummary.title && <span> • {audioSummary.title.slice(0, 50)}...</span>}
              </div>
            )}
            <div style={{ marginBottom: '16px' }}>
              <strong>Enhanced AI Summary:</strong>
              <p style={{ marginTop: '8px', lineHeight: '1.6' }}>
                {audioSummary.text}
              </p>
            </div>
            {audioSummary.audioUrl && (
              <div>
                <p style={{ fontSize: '0.9rem', color: '#666', marginBottom: '8px' }}>
                  🎵 Generated with Google Gemini 2.5 Pro TTS
                </p>
                <audio controls style={{ width: '100%', marginBottom: '16px' }}>
                  <source src={audioSummary.audioUrl} type="audio/wav" />
                  <source src={audioSummary.audioUrl} type="audio/mpeg" />
                  Your browser does not support audio playback.
                </audio>
              </div>
            )}
            <CloseButton onClick={closeModal}>Close</CloseButton>
          </ModalContent>
        </ModalOverlay>
      )}

      {/* Video Script Modal */}
      {modalOpen === 'video' && videoScript && (
        <ModalOverlay onClick={closeModal}>
          <ModalContent onClick={(e) => e.stopPropagation()}>
            <ModalTitle>🎬 Video Explainer Script</ModalTitle>
            <pre style={{ 
              whiteSpace: 'pre-wrap', 
              lineHeight: '1.6', 
              background: '#f5f5f5',
              padding: '16px',
              borderRadius: '4px',
              fontSize: '0.9rem'
            }}>
              {videoScript.script}
            </pre>
            <CloseButton onClick={closeModal}>Close</CloseButton>
          </ModalContent>
        </ModalOverlay>
      )}
    </ResultsContainer>
  );
};

export default PaperResults;
