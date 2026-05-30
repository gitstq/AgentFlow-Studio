"""
AgentFlow Studio - AI Agent Workflow Visual Orchestration and Monitoring Platform

A lightweight, powerful platform for designing, executing, and monitoring
AI agent workflows with visual DAG orchestration.
"""

__version__ = "1.0.0"
__author__ = "SOLO Agent"
__license__ = "MIT"

from agentflow_studio.core.engine import WorkflowEngine
from agentflow_studio.core.orchestrator import AgentOrchestrator
from agentflow_studio.models.workflow import Workflow, WorkflowNode, WorkflowEdge

__all__ = [
    "WorkflowEngine",
    "AgentOrchestrator", 
    "Workflow",
    "WorkflowNode",
    "WorkflowEdge",
    "__version__",
]
