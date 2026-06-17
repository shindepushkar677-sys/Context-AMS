export interface MemoryNode {
  id: string;
  content: string;
  context_tags: string[];
  importance: number;
  timestamp: string;
  usage_frequency: number;
  cluster_id?: number | null;
}

export interface MemoryEdge {
  source_id: string;
  target_id: string;
  relation: string;
  weight: number;
}

export interface MemoryInsights {
  total_memories: number;
  most_used: MemoryNode[];
  decaying_memories: MemoryNode[];
  cluster_summary: Array<{
    cluster_id: number;
    size: number;
    avg_importance: number;
  }>;
}

export interface MemoryGraphPayload {
  nodes: MemoryNode[];
  edges: MemoryEdge[];
  insights: MemoryInsights;
}