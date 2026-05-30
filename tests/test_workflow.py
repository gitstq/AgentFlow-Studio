"""
Unit tests for AgentFlow Studio.
"""

import pytest
from datetime import datetime

from agentflow_studio.models.workflow import (
    NodeType,
    NodeStatus,
    AgentProvider,
    Workflow,
    WorkflowNode,
    WorkflowEdge,
)
from agentflow_studio.core.engine import WorkflowEngine


class TestWorkflowModels:
    """Tests for workflow models."""
    
    def test_create_workflow_node(self):
        """Test creating a workflow node."""
        node = WorkflowNode(
            name="Test Agent",
            type=NodeType.AGENT,
            agent_provider=AgentProvider.ANTHROPIC,
            agent_model="claude-sonnet-4-20250514",
        )
        
        assert node.name == "Test Agent"
        assert node.type == NodeType.AGENT
        assert node.status == NodeStatus.PENDING
        assert node.agent_provider == AgentProvider.ANTHROPIC
    
    def test_create_workflow_edge(self):
        """Test creating a workflow edge."""
        edge = WorkflowEdge(
            source="node1",
            target="node2",
        )
        
        assert edge.source == "node1"
        assert edge.target == "node2"
    
    def test_create_workflow(self):
        """Test creating a complete workflow."""
        workflow = Workflow(
            name="Test Workflow",
            description="A test workflow",
            nodes=[
                WorkflowNode(id="start", name="Start", type=NodeType.START),
                WorkflowNode(id="end", name="End", type=NodeType.END),
            ],
            edges=[
                WorkflowEdge(source="start", target="end"),
            ],
        )
        
        assert workflow.name == "Test Workflow"
        assert len(workflow.nodes) == 2
        assert len(workflow.edges) == 1
    
    def test_workflow_topological_sort(self):
        """Test topological sorting of workflow nodes."""
        workflow = Workflow(
            name="Test Workflow",
            nodes=[
                WorkflowNode(id="start", name="Start", type=NodeType.START),
                WorkflowNode(id="middle", name="Middle", type=NodeType.AGENT),
                WorkflowNode(id="end", name="End", type=NodeType.END),
            ],
            edges=[
                WorkflowEdge(source="start", target="middle"),
                WorkflowEdge(source="middle", target="end"),
            ],
        )
        
        order = workflow.topological_sort()
        
        assert order.index("start") < order.index("middle")
        assert order.index("middle") < order.index("end")
    
    def test_workflow_get_node(self):
        """Test getting a node from workflow."""
        workflow = Workflow(
            name="Test Workflow",
            nodes=[
                WorkflowNode(id="test-node", name="Test", type=NodeType.AGENT),
            ],
        )
        
        node = workflow.get_node("test-node")
        assert node is not None
        assert node.name == "Test"
        
        missing = workflow.get_node("nonexistent")
        assert missing is None


class TestWorkflowEngine:
    """Tests for workflow engine."""
    
    @pytest.fixture
    def engine(self):
        """Create a workflow engine instance."""
        return WorkflowEngine()
    
    @pytest.mark.asyncio
    async def test_execute_start_node(self, engine):
        """Test executing a start node."""
        node = WorkflowNode(
            id="start",
            name="Start",
            type=NodeType.START,
        )
        
        workflow = Workflow(name="Test", nodes=[node], edges=[])
        context = {"input": {"message": "Hello"}}
        
        result = await engine.execute_node(node, context, workflow)
        
        assert result["status"] == "started"
        assert "input" in result
    
    @pytest.mark.asyncio
    async def test_execute_delay_node(self, engine):
        """Test executing a delay node."""
        node = WorkflowNode(
            id="delay",
            name="Delay",
            type=NodeType.DELAY,
            config={"seconds": 0.1},
        )
        
        workflow = Workflow(name="Test", nodes=[node], edges=[])
        context = {}
        
        result = await engine.execute_node(node, context, workflow)
        
        assert "delayed" in result
        assert result["delayed"] == 0.1
    
    @pytest.mark.asyncio
    async def test_execute_simple_workflow(self, engine):
        """Test executing a simple workflow."""
        workflow = Workflow(
            name="Simple Test",
            nodes=[
                WorkflowNode(id="start", name="Start", type=NodeType.START),
                WorkflowNode(id="end", name="End", type=NodeType.END),
            ],
            edges=[
                WorkflowEdge(source="start", target="end"),
            ],
        )
        
        execution = await engine.execute_workflow(workflow, {"test": "data"})
        
        assert execution.status == NodeStatus.SUCCESS
        assert "start" in execution.node_states
        assert "end" in execution.node_states


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
