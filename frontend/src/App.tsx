import React, { useState } from 'react';
import styled from 'styled-components';
import SearchInterface from './components/SearchInterface';
import PaperResults from './components/PaperResults';
import KnowledgeGraph from './components/KnowledgeGraph';
import PhotoVideoGenerator from './components/PhotoVideoGenerator';
import ErrorBoundary from './components/ErrorBoundary';
import { Paper, KnowledgeGraphData } from './types';

// Simple, functional styling
const AppContainer = styled.div`
  min-height: 100vh;
  background: #f5f5f5;
  color: #333;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
`;

const Header = styled.header`
  background: white;
  border-bottom: 1px solid #e0e0e0;
  padding: 1rem 2rem;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
`;

const HeaderContent = styled.div`
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
`;

const Title = styled.h1`
  font-size: 2rem;
  font-weight: 600;
  margin: 0;
  color: #2563eb;
`;

const Subtitle = styled.p`
  margin: 0.5rem 0 0 0;
  color: #6b7280;
  font-size: 0.9rem;
`;

const MainContainer = styled.div`
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
  display: grid;
  grid-template-columns: 1fr 400px;
  gap: 2rem;
  
  @media (max-width: 1024px) {
    grid-template-columns: 1fr;
  }
`;

const LeftColumn = styled.div`
  display: flex;
  flex-direction: column;
  gap: 2rem;
`;

const RightColumn = styled.div`
  display: flex;
  flex-direction: column;
  gap: 2rem;
`;

const Section = styled.div`
  background: white;
  border-radius: 8px;
  padding: 1.5rem;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
  border: 1px solid #e5e7eb;
`;

const SectionTitle = styled.h3`
  margin: 0 0 1rem 0;
  font-size: 1.1rem;
  font-weight: 600;
  color: #1f2937;
`;

const VideoButton = styled.button`
  background: #2563eb;
  border: none;
  border-radius: 6px;
  color: white;
  padding: 0.75rem 1.5rem;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.2s;
  margin-right: 1rem;
  
  &:hover:not(:disabled) {
    background: #1d4ed8;
  }
  
  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }
`;

const VideoGeneratorButton = styled.button`
  background: #10b981;
  border: none;
  border-radius: 6px;
  color: white;
  padding: 0.75rem 1.5rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  
  &:hover:not(:disabled) {
    background: #059669;
    transform: translateY(-1px);
  }
  
  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
  }
`;

const HeaderButtons = styled.div`
  display: flex;
  align-items: center;
  gap: 1rem;
`;

const Modal = styled.div`
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
`;

const ModalContent = styled.div`
  background: white;
  border-radius: 12px;
  padding: 2rem;
  max-width: 600px;
  width: 90vw;
  max-height: 80vh;
  overflow-y: auto;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
`;

const ModalHeader = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  border-bottom: 1px solid #e5e7eb;
  padding-bottom: 1rem;
`;

const ModalTitle = styled.h2`
  margin: 0;
  font-size: 1.5rem;
  font-weight: 600;
  color: #1f2937;
`;

const CloseButton = styled.button`
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: #6b7280;
  padding: 0.5rem;
  border-radius: 50%;
  
  &:hover {
    background: #f3f4f6;
    color: #374151;
  }
`;

const InsightText = styled.div`
  line-height: 1.6;
  color: #4b5563;
  font-size: 0.95rem;
  
  p {
    margin-bottom: 1rem;
  }
`;

const StatusMessage = styled.div`
  text-align: center;
  color: #6b7280;
  padding: 2rem;
  font-style: italic;
`;

function App() {
  const [papers, setPapers] = useState<Paper[]>([]);
  const [selectedPapers, setSelectedPapers] = useState<Paper[]>([]);
  const [loading, setLoading] = useState(false);
  const [knowledgeGraphData, setKnowledgeGraphData] = useState<KnowledgeGraphData | null>(null);
  const [insights, setInsights] = useState<string>('');
  const [videoGenerating, setVideoGenerating] = useState(false);
  const [showVideoModal, setShowVideoModal] = useState(false);

  // Auto-update knowledge graph when selected papers change
  const handleGenerateKnowledgeGraph = React.useCallback(async () => {
    if (selectedPapers.length === 0) {
      setKnowledgeGraphData(null);
      return;
    }
    
    try {
      const response = await fetch('http://localhost:5001/api/knowledge_graph', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ 
          paper_ids: selectedPapers.map(p => p.id) 
        }),
      });
      
      if (response.ok) {
        const data = await response.json();
        setKnowledgeGraphData(data);
      }
    } catch (error) {
      console.error('Knowledge graph generation failed:', error);
    }
  }, [selectedPapers]);

  React.useEffect(() => {
    handleGenerateKnowledgeGraph();
  }, [selectedPapers, handleGenerateKnowledgeGraph]);

  // Load sample papers on startup
  const loadSamplePapers = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:5001/api/search', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ query: 'machine learning artificial intelligence' }),
      });
      
      if (response.ok) {
        const data = await response.json();
        setPapers(data.papers || []);
      }
    } catch (error) {
      console.error('Load sample papers failed:', error);
    }
    setLoading(false);
  };

  // Auto-load sample papers on component mount
  React.useEffect(() => {
    loadSamplePapers();
  }, []);

  const handleSearch = async (query: string) => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:5001/api/search', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ query }),
      });
      
      if (response.ok) {
        const data = await response.json();
        setPapers(data.papers || []);
      }
    } catch (error) {
      console.error('Search failed:', error);
      setPapers([]);
    }
    setLoading(false);
  };

  const handlePaperSelect = (paper: Paper) => {
    const isSelected = selectedPapers.find(p => p.id === paper.id);
    if (isSelected) {
      setSelectedPapers(selectedPapers.filter(p => p.id !== paper.id));
    } else {
      setSelectedPapers([...selectedPapers, paper]);
    }
  };

  const generateInsights = React.useCallback(async () => {
    if (selectedPapers.length === 0) {
      setInsights('');
      return;
    }
    
    try {
      const response = await fetch('http://localhost:5001/api/generate_summary', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          title: selectedPapers.map(p => p.title).join(', '),
          abstract: selectedPapers.map(p => p.abstract).join('\n\n')
        }),
      });

      if (response.ok) {
        const data = await response.json();
        setInsights(data.summary || 'No insights available');
      }
    } catch (error) {
      console.error('Insights generation failed:', error);
      setInsights('Failed to generate insights');
    }
  }, [selectedPapers]);

  React.useEffect(() => {
    generateInsights();
  }, [selectedPapers, generateInsights]);

  const generateVideo = async () => {
    if (selectedPapers.length === 0) return;
    
    setVideoGenerating(true);
    try {
      const response = await fetch('http://localhost:5001/api/video_script', {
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
        const data = await response.json();
        const scriptContent = `Research Paper Video Script\n\n${data.script}\n\nRecommendations: Use services like Synthesia, Loom, or D-ID to create videos from this script.`;
        const blob = new Blob([scriptContent], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'research_video_script.txt';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        
        alert('Video script generated and downloaded!');
      } else {
        alert('Failed to generate video script');
      }
    } catch (error) {
      console.error('Video generation failed:', error);
      alert('Failed to generate video script');
    } finally {
      setVideoGenerating(false);
    }
  };

  return (
    <AppContainer>
      <Header>
        <HeaderContent>
          <div>
            <Title>🧠 Research Paper GPT</Title>
            <Subtitle>AI-powered research analysis and knowledge graphs</Subtitle>
          </div>
          <HeaderButtons>
            <VideoButton 
              onClick={generateVideo} 
              disabled={selectedPapers.length === 0 || videoGenerating}
            >
              {videoGenerating ? '⏳ Generating...' : '📄 Video Script'}
            </VideoButton>
            <VideoGeneratorButton
              onClick={() => setShowVideoModal(true)}
              disabled={selectedPapers.length === 0}
            >
              🎬 Generate Video
            </VideoGeneratorButton>
          </HeaderButtons>
        </HeaderContent>
      </Header>

      <MainContainer>
        <LeftColumn>
          <Section>
            <SectionTitle>🔍 Search Research Papers</SectionTitle>
            <ErrorBoundary>
              <SearchInterface 
                onSearch={handleSearch} 
                loading={loading} 
              />
            </ErrorBoundary>
          </Section>

          <Section>
            <SectionTitle>📚 Papers ({selectedPapers.length} selected)</SectionTitle>
            <ErrorBoundary>
              <PaperResults
                papers={papers}
                selectedPapers={selectedPapers}
                onPaperSelect={handlePaperSelect}
                onGenerateKnowledgeGraph={handleGenerateKnowledgeGraph}
              />
            </ErrorBoundary>
          </Section>
        </LeftColumn>

        <RightColumn>
          <Section style={{ height: '450px' }}>
            <SectionTitle>🕸️ Knowledge Graph</SectionTitle>
            <ErrorBoundary>
              {knowledgeGraphData ? (
                <KnowledgeGraph 
                  data={knowledgeGraphData}
                  selectedPapers={selectedPapers}
                />
              ) : (
                <StatusMessage>
                  Select papers to generate knowledge graph
                </StatusMessage>
              )}
            </ErrorBoundary>
          </Section>

          <Section>
            <SectionTitle>💡 AI Insights</SectionTitle>
            {insights ? (
              <InsightText>
                {insights.split('\n').map((paragraph, index) => (
                  <p key={index}>{paragraph}</p>
                ))}
              </InsightText>
            ) : (
              <StatusMessage>
                Select papers to get AI insights
              </StatusMessage>
            )}
          </Section>
        </RightColumn>
      </MainContainer>

      {/* Video Generation Modal */}
      {showVideoModal && (
        <Modal onClick={() => setShowVideoModal(false)}>
          <ModalContent onClick={(e) => e.stopPropagation()}>
            <ModalHeader>
              <ModalTitle>🎬 Professional Video Generation</ModalTitle>
              <CloseButton onClick={() => setShowVideoModal(false)}>
                ✕
              </CloseButton>
            </ModalHeader>
            <ErrorBoundary>
              <PhotoVideoGenerator
                selectedPapers={selectedPapers}
                onClose={() => setShowVideoModal(false)}
              />
            </ErrorBoundary>
          </ModalContent>
        </Modal>
      )}
    </AppContainer>
  );
}

export default App;
