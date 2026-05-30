"""
FastAPI Application - REST API and WebSocket endpoints for AgentFlow Studio.
"""

import json
import logging
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from agentflow_studio.core.engine import WorkflowEngine
from agentflow_studio.core.orchestrator import AgentOrchestrator
from agentflow_studio.models.workflow import (
    AgentProvider,
    NodeStatus,
    NodeType,
    Workflow,
    WorkflowEdge,
    WorkflowExecution,
    WorkflowNode,
)

logger = logging.getLogger(__name__)

# Global instances
engine: Optional[WorkflowEngine] = None
orchestrator: Optional[AgentOrchestrator] = None
workflows: Dict[str, Workflow] = {}
executions: Dict[str, WorkflowExecution] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    global engine, orchestrator
    
    # Startup
    logger.info("Starting AgentFlow Studio...")
    engine = WorkflowEngine()
    orchestrator = AgentOrchestrator()
    
    # Register agent node handler
    async def agent_handler(node: WorkflowNode, context: Dict, workflow: Workflow):
        return await orchestrator.execute_agent_node(node, context)
    
    engine.register_node_handler(NodeType.AGENT, agent_handler)
    
    # Register execution callback for WebSocket notifications
    async def notify_callback(event: str, data: Dict[str, Any]):
        await manager.broadcast({"event": event, "data": data})
    
    engine.register_callback(notify_callback)
    
    logger.info("AgentFlow Studio started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down AgentFlow Studio...")


app = FastAPI(
    title="AgentFlow Studio",
    description="AI Agent Workflow Visual Orchestration and Monitoring Platform",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# WebSocket Connection Manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                pass


manager = ConnectionManager()


# Request/Response Models
class CreateWorkflowRequest(BaseModel):
    name: str
    description: Optional[str] = None
    nodes: List[Dict[str, Any]] = []
    edges: List[Dict[str, Any]] = []
    variables: Dict[str, Any] = {}


class ExecuteWorkflowRequest(BaseModel):
    workflow_id: str
    input_data: Optional[Dict[str, Any]] = None
    variables: Optional[Dict[str, Any]] = None


class AddNodeRequest(BaseModel):
    workflow_id: str
    node: Dict[str, Any]


class AddEdgeRequest(BaseModel):
    workflow_id: str
    edge: Dict[str, Any]


class RegisterAgentRequest(BaseModel):
    provider: AgentProvider
    api_key: str
    model: Optional[str] = None
    set_default: bool = False


# API Endpoints

@app.get("/")
async def root():
    """Root endpoint - returns API info."""
    return {
        "name": "AgentFlow Studio",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "workflows": "/api/workflows",
            "executions": "/api/executions",
            "agents": "/api/agents",
            "templates": "/api/templates",
            "docs": "/docs",
        }
    }


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "workflows_count": len(workflows),
        "active_executions": len(engine._active_executions) if engine else 0,
    }


# Workflow Endpoints

@app.get("/api/workflows")
async def list_workflows():
    """List all workflows."""
    return {
        "workflows": [
            {
                "id": w.id,
                "name": w.name,
                "description": w.description,
                "nodes_count": len(w.nodes),
                "edges_count": len(w.edges),
                "created_at": w.created_at.isoformat(),
                "updated_at": w.updated_at.isoformat(),
            }
            for w in workflows.values()
        ]
    }


@app.post("/api/workflows")
async def create_workflow(request: CreateWorkflowRequest):
    """Create a new workflow."""
    workflow = Workflow(
        name=request.name,
        description=request.description,
        nodes=[WorkflowNode(**n) for n in request.nodes],
        edges=[WorkflowEdge(**e) for e in request.edges],
        variables=request.variables,
    )
    workflows[workflow.id] = workflow
    
    return {
        "id": workflow.id,
        "name": workflow.name,
        "message": "Workflow created successfully",
    }


@app.get("/api/workflows/{workflow_id}")
async def get_workflow(workflow_id: str):
    """Get a workflow by ID."""
    if workflow_id not in workflows:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    return workflows[workflow_id].model_dump()


@app.put("/api/workflows/{workflow_id}")
async def update_workflow(workflow_id: str, request: CreateWorkflowRequest):
    """Update a workflow."""
    if workflow_id not in workflows:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    workflow = workflows[workflow_id]
    workflow.name = request.name
    workflow.description = request.description
    workflow.nodes = [WorkflowNode(**n) for n in request.nodes]
    workflow.edges = [WorkflowEdge(**e) for e in request.edges]
    workflow.variables = request.variables
    workflow.updated_at = datetime.utcnow()
    
    return {"message": "Workflow updated successfully", "id": workflow_id}


@app.delete("/api/workflows/{workflow_id}")
async def delete_workflow(workflow_id: str):
    """Delete a workflow."""
    if workflow_id not in workflows:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    del workflows[workflow_id]
    return {"message": "Workflow deleted successfully"}


@app.post("/api/workflows/{workflow_id}/nodes")
async def add_node(workflow_id: str, request: AddNodeRequest):
    """Add a node to a workflow."""
    if workflow_id not in workflows:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    node = WorkflowNode(**request.node)
    workflows[workflow_id].nodes.append(node)
    workflows[workflow_id].updated_at = datetime.utcnow()
    
    return {"message": "Node added successfully", "node_id": node.id}


@app.post("/api/workflows/{workflow_id}/edges")
async def add_edge(workflow_id: str, request: AddEdgeRequest):
    """Add an edge to a workflow."""
    if workflow_id not in workflows:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    edge = WorkflowEdge(**request.edge)
    workflows[workflow_id].edges.append(edge)
    workflows[workflow_id].updated_at = datetime.utcnow()
    
    return {"message": "Edge added successfully", "edge_id": edge.id}


# Execution Endpoints

@app.post("/api/executions")
async def execute_workflow(request: ExecuteWorkflowRequest):
    """Execute a workflow."""
    if request.workflow_id not in workflows:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    if not engine:
        raise HTTPException(status_code=500, detail="Engine not initialized")
    
    workflow = workflows[request.workflow_id]
    execution = await engine.execute_workflow(
        workflow=workflow,
        input_data=request.input_data,
        variables=request.variables,
    )
    
    executions[execution.id] = execution
    
    return {
        "execution_id": execution.id,
        "workflow_id": request.workflow_id,
        "status": execution.status,
        "message": "Workflow execution started",
    }


@app.get("/api/executions/{execution_id}")
async def get_execution(execution_id: str):
    """Get execution status and results."""
    if execution_id not in executions:
        raise HTTPException(status_code=404, detail="Execution not found")
    
    return executions[execution_id].model_dump()


@app.post("/api/executions/{execution_id}/stop")
async def stop_execution(execution_id: str):
    """Stop a running execution."""
    if not engine:
        raise HTTPException(status_code=500, detail="Engine not initialized")
    
    success = await engine.stop_execution(execution_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Execution not found or already completed")
    
    return {"message": "Execution stopped", "execution_id": execution_id}


# Agent Endpoints

@app.post("/api/agents/register")
async def register_agent(request: RegisterAgentRequest):
    """Register an AI agent provider."""
    if not orchestrator:
        raise HTTPException(status_code=500, detail="Orchestrator not initialized")
    
    if request.provider == AgentProvider.OPENAI:
        from agentflow_studio.core.orchestrator import OpenAIClient
        client = OpenAIClient(api_key=request.api_key, model=request.model)
    elif request.provider == AgentProvider.ANTHROPIC:
        from agentflow_studio.core.orchestrator import AnthropicClient
        client = AnthropicClient(api_key=request.api_key, model=request.model)
    elif request.provider == AgentProvider.GOOGLE:
        from agentflow_studio.core.orchestrator import GoogleClient
        client = GoogleClient(api_key=request.api_key, model=request.model)
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported provider: {request.provider}")
    
    orchestrator.register_client(request.provider, client, request.set_default)
    
    return {
        "message": f"Agent provider {request.provider} registered successfully",
        "provider": request.provider,
        "model": client.model,
    }


@app.get("/api/agents/providers")
async def list_providers():
    """List available agent providers."""
    if not orchestrator:
        raise HTTPException(status_code=500, detail="Orchestrator not initialized")
    
    return {
        "providers": orchestrator.get_available_providers(),
        "default": orchestrator.get_default_provider(),
    }


# Template Endpoints

@app.get("/api/templates")
async def list_templates():
    """List workflow templates."""
    templates = [
        {
            "id": "simple-chat",
            "name": "Simple Chat Agent",
            "description": "A basic single-agent chat workflow",
            "category": "basic",
        },
        {
            "id": "multi-agent",
            "name": "Multi-Agent Collaboration",
            "description": "Multiple agents working together",
            "category": "advanced",
        },
        {
            "id": "research-assistant",
            "name": "Research Assistant",
            "description": "Agent workflow for research tasks",
            "category": "productivity",
        },
    ]
    
    return {"templates": templates}


@app.get("/api/templates/{template_id}")
async def get_template(template_id: str):
    """Get a workflow template."""
    templates = {
        "simple-chat": Workflow(
            id="simple-chat",
            name="Simple Chat Agent",
            description="A basic single-agent chat workflow",
            nodes=[
                WorkflowNode(id="start", name="Start", type=NodeType.START, position={"x": 100, "y": 200}),
                WorkflowNode(
                    id="agent",
                    name="Chat Agent",
                    type=NodeType.AGENT,
                    position={"x": 300, "y": 200},
                    agent_provider=AgentProvider.ANTHROPIC,
                    agent_model="claude-sonnet-4-20250514",
                    agent_prompt="You are a helpful assistant. Respond to: {{input}}",
                ),
                WorkflowNode(id="end", name="End", type=NodeType.END, position={"x": 500, "y": 200}),
            ],
            edges=[
                WorkflowEdge(id="e1", source="start", target="agent"),
                WorkflowEdge(id="e2", source="agent", target="end"),
            ],
            is_template=True,
        ),
    }
    
    if template_id not in templates:
        raise HTTPException(status_code=404, detail="Template not found")
    
    return templates[template_id].model_dump()


# WebSocket Endpoint

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates."""
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
                # Handle incoming WebSocket messages
                if message.get("type") == "ping":
                    await websocket.send_json({"type": "pong"})
            except json.JSONDecodeError:
                await websocket.send_json({"type": "error", "message": "Invalid JSON"})
    except WebSocketDisconnect:
        manager.disconnect(websocket)


# Import/Export Endpoints

@app.post("/api/workflows/import")
async def import_workflow(file: UploadFile = File(...)):
    """Import a workflow from JSON file."""
    content = await file.read()
    try:
        data = json.loads(content)
        workflow = Workflow(**data)
        workflows[workflow.id] = workflow
        return {"message": "Workflow imported successfully", "id": workflow.id}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid workflow file: {str(e)}")


@app.get("/api/workflows/{workflow_id}/export")
async def export_workflow(workflow_id: str):
    """Export a workflow as JSON."""
    if workflow_id not in workflows:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    return JSONResponse(
        content=workflows[workflow_id].model_dump(),
        headers={
            "Content-Disposition": f"attachment; filename=workflow-{workflow_id}.json"
        }
    )
