export interface Paper {
  id: number;
  title: string;
  abstract: string;
  authors: string[];
  year: number;
  citations: number;
  keywords: string[];
  link?: string;
  venue?: string;
  url?: string;
}

export interface KnowledgeGraphNode {
  id: string;
  label: string;
  type: 'paper' | 'keyword' | 'entity';
  data?: Paper;
  color?: string;
  size?: number;
  description?: string;
  entity_type?: string;
}

export interface KnowledgeGraphEdge {
  from: string;
  to: string;
  type: string;
  weight?: number;
  color?: string;
  width?: number;
  description?: string;
}

export interface KnowledgeGraphData {
  nodes: KnowledgeGraphNode[];
  edges: KnowledgeGraphEdge[];
  ai_insights?: {
    entities: Array<{
      name: string;
      type: string;
      description: string;
    }>;
    relationships: Array<{
      source: string;
      target: string;
      type: string;
      description: string;
    }>;
  };
}

export interface AudioSummary {
  text: string;
  audioUrl?: string;
  voice?: string;
  title?: string;
}

export interface VideoScript {
  script: string;
  scenes?: string[];
}
