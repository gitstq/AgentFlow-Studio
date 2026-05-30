"""
Workflow Models - Define data structures for workflows, nodes, and edges.
"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import uuid4

from pydantic import BaseModel, Field


class NodeType(str, Enum):
    """Types of workflow nodes."""
    
    START = "start"
    END = "end"
    AGENT = "agent"
    CONDITION = "condition"
    PARALLEL = "parallel"
    LOOP = "loop"
    TRANSFORM = "transform"
    HTTP = "http"
    CODE = "code"
    DELAY = "delay"


class NodeStatus(str, Enum):
    """Execution status of a node."""
    
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"


class AgentProvider(str, Enum):
    """Supported AI agent providers."""
    
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    CUSTOM = "custom"


class WorkflowNode(BaseModel):
    """A node in the workflow DAG."""
    
    id: str = Field(default_factory=lambda: str(uuid4())[:8])
    name: str
    type: NodeType
    position: Dict[str, float] = Field(default_factory=lambda: {"x": 0, "y": 0})
    config: Dict[str, Any] = Field(default_factory=dict)
    input_schema: Optional[Dict[str, Any]] = None
    output_schema: Optional[Dict[str, Any]] = None
    
    # Agent-specific config
    agent_provider: Optional[AgentProvider] = None
    agent_model: Optional[str] = None
    agent_prompt: Optional[str] = None
    
    # Execution state
    status: NodeStatus = NodeStatus.PENDING
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    class Config:
        use_enum_values = True


class WorkflowEdge(BaseModel):
    """An edge connecting two nodes in the workflow."""
    
    id: str = Field(default_factory=lambda: str(uuid4())[:8])
    source: str
    target: str
    source_handle: Optional[str] = None
    target_handle: Optional[str] = None
    label: Optional[str] = None
    condition: Optional[Dict[str, Any]] = None  # For conditional edges


class WorkflowExecution(BaseModel):
    """Execution record of a workflow."""
    
    id: str = Field(default_factory=lambda: str(uuid4())[:8])
    workflow_id: str
    status: NodeStatus = NodeStatus.PENDING
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    node_states: Dict[str, NodeStatus] = Field(default_factory=dict)
    results: Dict[str, Any] = Field(default_factory=dict)
    errors: Dict[str, str] = Field(default_factory=dict)
    total_tokens: int = 0
    total_cost: float = 0.0


class Workflow(BaseModel):
    """A complete workflow definition."""
    
    id: str = Field(default_factory=lambda: str(uuid4())[:8])
    name: str
    description: Optional[str] = None
    version: str = "1.0.0"
    nodes: List[WorkflowNode] = Field(default_factory=list)
    edges: List[WorkflowEdge] = Field(default_factory=list)
    variables: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    tags: List[str] = Field(default_factory=list)
    is_template: bool = False
    
    def get_node(self, node_id: str) -> Optional[WorkflowNode]:
        """Get a node by ID."""
        for node in self.nodes:
            if node.id == node_id:
                return node
        return None
    
    def get_start_node(self) -> Optional[WorkflowNode]:
        """Get the start node of the workflow."""
        for node in self.nodes:
            if node.type == NodeType.START:
                return node
        return None
    
    def get_outgoing_edges(self, node_id: str) -> List[WorkflowEdge]:
        """Get all edges outgoing from a node."""
        return [e for e in self.edges if e.source == node_id]
    
    def get_incoming_edges(self, node_id: str) -> List[WorkflowEdge]:
        """Get all edges incoming to a node."""
        return [e for e in self.edges if e.target == node_id]
    
    def topological_sort(self) -> List[str]:
        """Return nodes in topological order."""
        in_degree = {n.id: 0 for n in self.nodes}
        for edge in self.edges:
            if edge.target in in_degree:
                in_degree[edge.target] += 1
        
        queue = [n_id for n_id, deg in in_degree.items() if deg == 0]
        result = []
        
        while queue:
            node_id = queue.pop(0)
            result.append(node_id)
            
            for edge in self.get_outgoing_edges(node_id):
                if edge.target in in_degree:
                    in_degree[edge.target] -= 1
                    if in_degree[edge.target] == 0:
                        queue.append(edge.target)
        
        return result


class WorkflowTemplate(BaseModel):
    """A reusable workflow template."""
    
    id: str = Field(default_factory=lambda: str(uuid4())[:8])
    name: str
    description: str
    category: str
    workflow: Workflow
    author: Optional[str] = None
    downloads: int = 0
    rating: float = 0.0
