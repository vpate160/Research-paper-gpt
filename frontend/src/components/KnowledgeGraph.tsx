import React, { useEffect, useRef, useState, useCallback } from 'react';
import styled from 'styled-components';
import { Network } from 'vis-network';
import { KnowledgeGraphData, Paper } from '../types';

const GraphContainer = styled.div<{ isFullscreen?: boolean }>`
  background: #fafafa;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  height: ${props => props.isFullscreen ? '100vh' : '400px'};
  width: ${props => props.isFullscreen ? '100vw' : '100%'};
  position: ${props => props.isFullscreen ? 'fixed' : 'relative'};
  top: ${props => props.isFullscreen ? '0' : 'auto'};
  left: ${props => props.isFullscreen ? '0' : 'auto'};
  z-index: ${props => props.isFullscreen ? '2000' : 'auto'};
  overflow: hidden;
`;

const NetworkContainer = styled.div`
  width: 100%;
  height: 100%;
`;

const StatsOverlay = styled.div<{ isFullscreen?: boolean }>`
  position: absolute;
  top: 10px;
  right: 10px;
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid #e0e0e0;
  border-radius: 6px;
  padding: 8px 12px;
  font-size: ${props => props.isFullscreen ? '1rem' : '0.8rem'};
  color: #666;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
`;

const ControlsOverlay = styled.div`
  position: absolute;
  bottom: 10px;
  right: 10px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  align-items: flex-end;
`;

const ControlsRow = styled.div`
  display: flex;
  gap: 8px;
  align-items: center;
`;

const NavigationGrid = styled.div`
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  grid-template-rows: 1fr 1fr 1fr;
  gap: 4px;
  width: 96px;
  height: 96px;
  
  .nav-up { grid-column: 2; grid-row: 1; }
  .nav-left { grid-column: 1; grid-row: 2; }
  .nav-center { grid-column: 2; grid-row: 2; }
  .nav-right { grid-column: 3; grid-row: 2; }
  .nav-down { grid-column: 2; grid-row: 3; }
`;

const ControlButton = styled.button`
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid #e0e0e0;
  border-radius: 4px;
  padding: 8px 12px;
  cursor: pointer;
  font-size: 0.8rem;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  min-width: 28px;
  min-height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  
  &:hover {
    background: rgba(255, 255, 255, 1);
    border-color: #1976d2;
  }
  
  &:active {
    transform: translateY(1px);
  }
  
  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
`;

const ZoomButton = styled(ControlButton)`
  font-size: 1rem;
  font-weight: bold;
  min-width: 32px;
  min-height: 32px;
`;

const NavButton = styled(ControlButton)`
  font-size: 0.9rem;
  min-width: 28px;
  min-height: 28px;
  padding: 4px;
`;

const EmptyState = styled.div`
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  text-align: center;
  color: #888;
  
  .icon {
    font-size: 3rem;
    margin-bottom: 16px;
    opacity: 0.5;
  }
  
  .message {
    font-size: 1rem;
    margin-bottom: 8px;
  }
  
  .submessage {
    font-size: 0.9rem;
    opacity: 0.8;
  }
`;

// Fullscreen modal overlay
const FullscreenOverlay = styled.div<{ isVisible: boolean }>`
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.9);
  z-index: 2000;
  display: ${props => props.isVisible ? 'flex' : 'none'};
  flex-direction: column;
  padding: 20px;
`;

const FullscreenHeader = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  color: white;
  
  h3 {
    margin: 0;
    font-size: 1.5rem;
    font-weight: 500;
  }
`;

const FullscreenCloseButton = styled.button`
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 6px;
  color: white;
  padding: 8px 16px;
  cursor: pointer;
  font-size: 0.9rem;
  
  &:hover {
    background: rgba(255, 255, 255, 0.2);
    border-color: rgba(255, 255, 255, 0.5);
  }
`;

const FullscreenGraphContainer = styled.div`
  flex: 1;
  background: #fafafa;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  position: relative;
  overflow: hidden;
  min-height: 0;
`;

const FullscreenNetworkContainer = styled.div`
  width: 100%;
  height: 100%;
`;

const FullscreenControlsOverlay = styled.div`
  position: absolute;
  bottom: 20px;
  right: 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  align-items: flex-end;
`;

const FullscreenStatsOverlay = styled.div`
  position: absolute;
  top: 20px;
  right: 20px;
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid #e0e0e0;
  border-radius: 6px;
  padding: 12px 16px;
  font-size: 1rem;
  color: #666;
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
`;
const ModalOverlay = styled.div<{ isVisible: boolean }>`
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  z-index: 1000;
  display: ${props => props.isVisible ? 'flex' : 'none'};
  align-items: center;
  justify-content: center;
`;

const PaperModal = styled.div`
  background: white;
  border-radius: 8px;
  padding: 24px;
  max-width: 600px;
  max-height: 80vh;
  overflow-y: auto;
  margin: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
`;

const CloseButton = styled.button`
  background: #f5f5f5;
  border: 1px solid #ddd;
  border-radius: 4px;
  padding: 8px 16px;
  cursor: pointer;
  float: right;
  margin-top: 16px;
  
  &:hover {
    background: #e0e0e0;
  }
`;

const PaperTitle = styled.h3`
  margin: 0 2rem 1rem 0;
  color: #1976d2;
  font-size: 1.3rem;
  line-height: 1.4;
  cursor: pointer;
  text-decoration: underline;
  
  &:hover {
    color: #1565c0;
  }
`;

interface KnowledgeGraphProps {
  data: KnowledgeGraphData | null;
  selectedPapers: Paper[];
}

interface SelectedPaperInfo {
  paper: Paper;
  connections: number;
  keywords: string[];
}

const KnowledgeGraph: React.FC<KnowledgeGraphProps> = ({ data, selectedPapers }) => {
  const [modalVisible, setModalVisible] = useState(false);
  const [selectedPaperInfo, setSelectedPaperInfo] = useState<SelectedPaperInfo | null>(null);
  const [isFullscreen, setIsFullscreen] = useState(false);
  
  const networkRef = useRef<HTMLDivElement>(null);
  const fullscreenNetworkRef = useRef<HTMLDivElement>(null);
  const networkInstance = useRef<Network | null>(null);
  const fullscreenNetworkInstance = useRef<Network | null>(null);
  
  // Handle fullscreen toggle
  const toggleFullscreen = useCallback(() => {
    setIsFullscreen(prev => !prev);
  }, []);

  // Navigation and zoom controls
  const handleZoomIn = useCallback(() => {
    const activeNetwork = isFullscreen ? fullscreenNetworkInstance.current : networkInstance.current;
    if (activeNetwork) {
      const scale = activeNetwork.getScale() * 1.2;
      activeNetwork.moveTo({ scale });
    }
  }, [isFullscreen]);

  const handleZoomOut = useCallback(() => {
    const activeNetwork = isFullscreen ? fullscreenNetworkInstance.current : networkInstance.current;
    if (activeNetwork) {
      const scale = activeNetwork.getScale() * 0.8;
      activeNetwork.moveTo({ scale });
    }
  }, [isFullscreen]);

  const handleMove = useCallback((direction: 'up' | 'down' | 'left' | 'right') => {
    const activeNetwork = isFullscreen ? fullscreenNetworkInstance.current : networkInstance.current;
    if (activeNetwork) {
      const moveDistance = 100;
      const currentPosition = activeNetwork.getViewPosition();
      
      let newPosition = { ...currentPosition };
      
      switch (direction) {
        case 'up':
          newPosition.y -= moveDistance;
          break;
        case 'down':
          newPosition.y += moveDistance;
          break;
        case 'left':
          newPosition.x -= moveDistance;
          break;
        case 'right':
          newPosition.x += moveDistance;
          break;
      }
      
      activeNetwork.moveTo({
        position: newPosition,
        animation: {
          duration: 200,
          easingFunction: 'easeInOutQuad'
        }
      });
    }
  }, [isFullscreen]);

  const handleCenter = useCallback(() => {
    const activeNetwork = isFullscreen ? fullscreenNetworkInstance.current : networkInstance.current;
    if (activeNetwork) {
      activeNetwork.fit({
        animation: {
          duration: 500,
          easingFunction: 'easeInOutQuad'
        }
      });
    }
  }, [isFullscreen]);

  // Handle escape key for fullscreen
  useEffect(() => {
    const handleEscape = (event: KeyboardEvent) => {
      if (event.key === 'Escape' && isFullscreen) {
        setIsFullscreen(false);
      }
    };

    if (isFullscreen) {
      document.addEventListener('keydown', handleEscape);
      document.body.style.overflow = 'hidden';
    } else {
      document.body.style.overflow = 'unset';
    }

    return () => {
      document.removeEventListener('keydown', handleEscape);
      document.body.style.overflow = 'unset';
    };
  }, [isFullscreen]);

  // Simple network options
  const getNetworkOptions = useCallback(() => ({
    nodes: {
      borderWidth: 2,
      font: {
        size: 12,
        color: '#333'
      },
      shadow: false
    },
    edges: {
      width: 2,
      color: '#ccc',
      smooth: {
        enabled: true,
        type: 'dynamic',
        roundness: 0.5
      }
    },
    physics: {
      enabled: true,
      stabilization: {
        enabled: true,
        iterations: 100
      },
      barnesHut: {
        gravitationalConstant: -2000,
        centralGravity: 0.3,
        springLength: 95,
        springConstant: 0.04,
        damping: 0.09
      }
    },
    interaction: {
      dragNodes: true,
      dragView: true,
      zoomView: true
    }
  }), []);

  // Handle node click for paper details
  const handleNodeClick = useCallback((params: any) => {
    if (params.nodes.length > 0) {
      const nodeId = params.nodes[0];
      
      if (data) {
        const clickedNode = data.nodes.find(node => node.id === nodeId);
        
        if (clickedNode && clickedNode.type === 'paper') {
          const paperData = selectedPapers.find(paper => 
            paper.title === clickedNode.label || paper.id === nodeId
          );
          
          if (paperData) {
            const connections = data.edges.filter(edge => 
              edge.from === nodeId || edge.to === nodeId
            ).length;
            
            const connectedKeywords = data.edges
              .filter(edge => edge.from === nodeId || edge.to === nodeId)
              .map(edge => {
                const targetNodeId = edge.from === nodeId ? edge.to : edge.from;
                const targetNode = data.nodes.find(node => node.id === targetNodeId);
                return targetNode && targetNode.type === 'keyword' ? targetNode.label : null;
              })
              .filter(Boolean) as string[];
            
            setSelectedPaperInfo({
              paper: paperData,
              connections,
              keywords: connectedKeywords
            });
            
            setModalVisible(true);
          }
        }
      }
    }
  }, [data, selectedPapers]);

  // Handle paper title click to open source URL
  const handleTitleClick = (paper: Paper) => {
    const url = paper.url || paper.link;
    if (url) {
      window.open(url, '_blank', 'noopener,noreferrer');
    } else {
      const searchQuery = encodeURIComponent(paper.title);
      window.open(`https://scholar.google.com/scholar?q=${searchQuery}`, '_blank', 'noopener,noreferrer');
    }
  };

  // Initialize and update network
  useEffect(() => {
    if (!networkRef.current || !data) return;

    try {
      if (networkInstance.current) {
        networkInstance.current.destroy();
        networkInstance.current = null;
      }

      const networkData = {
        nodes: data.nodes.map(node => ({
          ...node,
          color: node.type === 'paper' ? '#2196f3' : node.type === 'keyword' ? '#ff9800' : '#4caf50',
          size: node.type === 'paper' ? 25 : 20,
          shape: 'dot'
        })),
        edges: data.edges
      };

      networkInstance.current = new Network(
        networkRef.current,
        networkData,
        getNetworkOptions()
      );

      networkInstance.current.on('click', handleNodeClick);

      networkInstance.current.once('stabilizationIterationsDone', () => {
        if (networkInstance.current) {
          networkInstance.current.fit();
        }
      });

    } catch (error) {
      console.error('Error creating network:', error);
    }

    return () => {
      if (networkInstance.current) {
        try {
          networkInstance.current.destroy();
        } catch (e) {
          console.warn('Error destroying network:', e);
        }
        networkInstance.current = null;
      }
    };
  }, [data, getNetworkOptions, handleNodeClick]);

  // Initialize fullscreen network when opened
  useEffect(() => {
    if (!isFullscreen || !fullscreenNetworkRef.current || !data) return;

    try {
      if (fullscreenNetworkInstance.current) {
        fullscreenNetworkInstance.current.destroy();
        fullscreenNetworkInstance.current = null;
      }

      const networkData = {
        nodes: data.nodes.map(node => ({
          ...node,
          color: node.type === 'paper' ? '#2196f3' : node.type === 'keyword' ? '#ff9800' : '#4caf50',
          size: node.type === 'paper' ? 25 : 20,
          shape: 'dot'
        })),
        edges: data.edges
      };

      fullscreenNetworkInstance.current = new Network(
        fullscreenNetworkRef.current,
        networkData,
        getNetworkOptions()
      );

      fullscreenNetworkInstance.current.on('click', handleNodeClick);

      fullscreenNetworkInstance.current.once('stabilizationIterationsDone', () => {
        if (fullscreenNetworkInstance.current) {
          fullscreenNetworkInstance.current.fit();
        }
      });

    } catch (error) {
      console.error('Error creating fullscreen network:', error);
    }

    return () => {
      if (fullscreenNetworkInstance.current) {
        try {
          fullscreenNetworkInstance.current.destroy();
        } catch (e) {
          console.warn('Error destroying fullscreen network:', e);
        }
        fullscreenNetworkInstance.current = null;
      }
    };
  }, [isFullscreen, data, getNetworkOptions, handleNodeClick]);

  if (!data || data.nodes.length === 0) {
    return (
      <GraphContainer isFullscreen={isFullscreen}>
        <EmptyState>
          <div className="icon">📊</div>
          <div className="message">No knowledge graph available</div>
          <div className="submessage">Select papers to see connections</div>
        </EmptyState>
        <ControlsOverlay>
          <ControlsRow>
            <ControlButton 
              onClick={toggleFullscreen}
              title="Open fullscreen graph"
            >
              � Fullscreen
            </ControlButton>
          </ControlsRow>
          
          <ControlsRow>
            <ZoomButton onClick={handleZoomIn} title="Zoom In">+</ZoomButton>
            <ZoomButton onClick={handleZoomOut} title="Zoom Out">−</ZoomButton>
            <ControlButton onClick={handleCenter} title="Center Graph">🎯</ControlButton>
          </ControlsRow>
          
          <NavigationGrid>
            <NavButton 
              className="nav-up" 
              onClick={() => handleMove('up')} 
              title="Move Up"
            >
              ↑
            </NavButton>
            <NavButton 
              className="nav-left" 
              onClick={() => handleMove('left')} 
              title="Move Left"
            >
              ←
            </NavButton>
            <NavButton 
              className="nav-center" 
              onClick={handleCenter} 
              title="Center"
            >
              ⌂
            </NavButton>
            <NavButton 
              className="nav-right" 
              onClick={() => handleMove('right')} 
              title="Move Right"
            >
              →
            </NavButton>
            <NavButton 
              className="nav-down" 
              onClick={() => handleMove('down')} 
              title="Move Down"
            >
              ↓
            </NavButton>
          </NavigationGrid>
        </ControlsOverlay>
      </GraphContainer>
    );
  }

  const paperNodes = data.nodes.filter(n => n.type === 'paper').length;
  const keywordNodes = data.nodes.filter(n => n.type === 'keyword').length;
  const entityNodes = data.nodes.filter(n => n.type === 'entity').length;
  const connections = data.edges.length;

  return (
    <>
      <GraphContainer isFullscreen={isFullscreen}>
        <NetworkContainer ref={networkRef} />
        <ControlsOverlay>
          <ControlsRow>
            <ControlButton 
              onClick={toggleFullscreen}
              title="Open fullscreen graph"
            >
              � Fullscreen
            </ControlButton>
          </ControlsRow>
          
          <ControlsRow>
            <ZoomButton onClick={handleZoomIn} title="Zoom In">+</ZoomButton>
            <ZoomButton onClick={handleZoomOut} title="Zoom Out">−</ZoomButton>
            <ControlButton onClick={handleCenter} title="Center Graph">🎯</ControlButton>
          </ControlsRow>
          
          <NavigationGrid>
            <NavButton 
              className="nav-up" 
              onClick={() => handleMove('up')} 
              title="Move Up"
            >
              ↑
            </NavButton>
            <NavButton 
              className="nav-left" 
              onClick={() => handleMove('left')} 
              title="Move Left"
            >
              ←
            </NavButton>
            <NavButton 
              className="nav-center" 
              onClick={handleCenter} 
              title="Center"
            >
              ⌂
            </NavButton>
            <NavButton 
              className="nav-right" 
              onClick={() => handleMove('right')} 
              title="Move Right"
            >
              →
            </NavButton>
            <NavButton 
              className="nav-down" 
              onClick={() => handleMove('down')} 
              title="Move Down"
            >
              ↓
            </NavButton>
          </NavigationGrid>
        </ControlsOverlay>
        <StatsOverlay isFullscreen={isFullscreen}>
          {paperNodes} Papers • {keywordNodes} Keywords • {entityNodes} Entities • {connections} Connections
        </StatsOverlay>
      </GraphContainer>

      <ModalOverlay isVisible={modalVisible} onClick={() => setModalVisible(false)}>
        <PaperModal onClick={(e) => e.stopPropagation()}>
          {selectedPaperInfo && (
            <>
              <PaperTitle 
                onClick={() => handleTitleClick(selectedPaperInfo.paper)}
                title="Click to open paper source"
              >
                {selectedPaperInfo.paper.title}
              </PaperTitle>
              
              <div style={{ marginBottom: '16px' }}>
                <strong>Authors:</strong> {selectedPaperInfo.paper.authors.join(', ')}
              </div>
              
              <div style={{ marginBottom: '16px' }}>
                <strong>Published:</strong> {selectedPaperInfo.paper.year} • 
                <strong> Connections:</strong> {selectedPaperInfo.connections} • 
                <strong> Keywords:</strong> {selectedPaperInfo.keywords.length}
              </div>

              <div style={{ marginBottom: '16px' }}>
                <strong>Abstract:</strong>
                <p style={{ marginTop: '8px', lineHeight: '1.6', color: '#555' }}>
                  {selectedPaperInfo.paper.abstract}
                </p>
              </div>

              {selectedPaperInfo.keywords.length > 0 && (
                <div>
                  <strong>Connected Keywords:</strong>
                  <div style={{ marginTop: '8px' }}>
                    {selectedPaperInfo.keywords.map((keyword, index) => (
                      <span
                        key={index}
                        style={{
                          display: 'inline-block',
                          background: '#f0f0f0',
                          color: '#333',
                          padding: '4px 8px',
                          borderRadius: '4px',
                          fontSize: '0.8rem',
                          margin: '2px 4px 2px 0'
                        }}
                      >
                        {keyword}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              <CloseButton onClick={() => setModalVisible(false)}>Close</CloseButton>
            </>
          )}
        </PaperModal>
      </ModalOverlay>

      {/* Fullscreen Graph Modal */}
      <FullscreenOverlay isVisible={isFullscreen} onClick={() => setIsFullscreen(false)}>
        <FullscreenHeader>
          <h3>Knowledge Graph - Full View</h3>
          <FullscreenCloseButton onClick={() => setIsFullscreen(false)}>
            Close (Esc)
          </FullscreenCloseButton>
        </FullscreenHeader>
        
        <FullscreenGraphContainer onClick={(e) => e.stopPropagation()}>
          <FullscreenNetworkContainer ref={fullscreenNetworkRef} />
          
          <FullscreenControlsOverlay>
            <ControlsRow>
              <ZoomButton onClick={handleZoomIn} title="Zoom In">+</ZoomButton>
              <ZoomButton onClick={handleZoomOut} title="Zoom Out">−</ZoomButton>
              <ControlButton onClick={handleCenter} title="Center Graph">🎯</ControlButton>
            </ControlsRow>
            
            <NavigationGrid>
              <NavButton 
                className="nav-up" 
                onClick={() => handleMove('up')} 
                title="Move Up"
              >
                ↑
              </NavButton>
              <NavButton 
                className="nav-left" 
                onClick={() => handleMove('left')} 
                title="Move Left"
              >
                ←
              </NavButton>
              <NavButton 
                className="nav-center" 
                onClick={handleCenter} 
                title="Center"
              >
                ⌂
              </NavButton>
              <NavButton 
                className="nav-right" 
                onClick={() => handleMove('right')} 
                title="Move Right"
              >
                →
              </NavButton>
              <NavButton 
                className="nav-down" 
                onClick={() => handleMove('down')} 
                title="Move Down"
              >
                ↓
              </NavButton>
            </NavigationGrid>
          </FullscreenControlsOverlay>
          
          <FullscreenStatsOverlay>
            {paperNodes} Papers • {keywordNodes} Keywords • {entityNodes} Entities • {connections} Connections
          </FullscreenStatsOverlay>
        </FullscreenGraphContainer>
      </FullscreenOverlay>
    </>
  );
};

export default KnowledgeGraph;
