"""
Workflow Engine - Execute workflows with DAG traversal and state management.
"""

import asyncio
import logging
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional

from agentflow_studio.models.workflow import (
    NodeStatus,
    NodeType,
    Workflow,
    WorkflowEdge,
    WorkflowExecution,
    WorkflowNode,
)

logger = logging.getLogger(__name__)


class WorkflowEngine:
    """
    Core workflow execution engine.
    
    Handles DAG traversal, node execution, state management,
    and parallel execution of workflow nodes.
    """
    
    def __init__(
        self,
        max_parallel_nodes: int = 5,
        execution_timeout: int = 3600,
        node_timeout: int = 300,
    ):
        self.max_parallel_nodes = max_parallel_nodes
        self.execution_timeout = execution_timeout
        self.node_timeout = node_timeout
        self._node_handlers: Dict[NodeType, Callable] = {}
        self._execution_callbacks: List[Callable] = []
        self._active_executions: Dict[str, WorkflowExecution] = {}
        
    def register_node_handler(self, node_type: NodeType, handler: Callable) -> None:
        """Register a custom handler for a node type."""
        self._node_handlers[node_type] = handler
        logger.info(f"Registered handler for node type: {node_type}")
    
    def register_callback(self, callback: Callable) -> None:
        """Register a callback for execution events."""
        self._execution_callbacks.append(callback)
    
    async def _notify_callbacks(self, event: str, data: Dict[str, Any]) -> None:
        """Notify all registered callbacks of an event."""
        for callback in self._execution_callbacks:
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(event, data)
                else:
                    callback(event, data)
            except Exception as e:
                logger.error(f"Callback error: {e}")
    
    async def execute_node(
        self,
        node: WorkflowNode,
        context: Dict[str, Any],
        workflow: Workflow,
    ) -> Dict[str, Any]:
        """
        Execute a single workflow node.
        
        Args:
            node: The node to execute
            context: Execution context with variables and previous results
            workflow: The parent workflow
            
        Returns:
            Node execution result
        """
        logger.info(f"Executing node: {node.name} ({node.id})")
        
        # Update node status
        node.status = NodeStatus.RUNNING
        node.started_at = datetime.utcnow()
        
        await self._notify_callbacks("node_started", {
            "node_id": node.id,
            "node_name": node.name,
            "workflow_id": workflow.id,
        })
        
        try:
            # Get handler for node type
            handler = self._node_handlers.get(node.type)
            
            if handler:
                result = await asyncio.wait_for(
                    handler(node, context, workflow),
                    timeout=self.node_timeout,
                )
            else:
                # Default handlers for built-in node types
                result = await self._execute_builtin_node(node, context, workflow)
            
            # Update node state
            node.status = NodeStatus.SUCCESS
            node.result = result
            node.completed_at = datetime.utcnow()
            
            await self._notify_callbacks("node_completed", {
                "node_id": node.id,
                "node_name": node.name,
                "workflow_id": workflow.id,
                "result": result,
            })
            
            return result
            
        except asyncio.TimeoutError:
            node.status = NodeStatus.FAILED
            node.error = f"Node execution timed out after {self.node_timeout}s"
            node.completed_at = datetime.utcnow()
            logger.error(f"Node {node.id} timed out")
            raise
            
        except Exception as e:
            node.status = NodeStatus.FAILED
            node.error = str(e)
            node.completed_at = datetime.utcnow()
            logger.error(f"Node {node.id} failed: {e}")
            
            await self._notify_callbacks("node_failed", {
                "node_id": node.id,
                "node_name": node.name,
                "workflow_id": workflow.id,
                "error": str(e),
            })
            raise
    
    async def _execute_builtin_node(
        self,
        node: WorkflowNode,
        context: Dict[str, Any],
        workflow: Workflow,
    ) -> Dict[str, Any]:
        """Execute built-in node types."""
        
        if node.type == NodeType.START:
            return {"status": "started", "input": context.get("input", {})}
        
        elif node.type == NodeType.END:
            return {"status": "completed", "output": context.get("output", {})}
        
        elif node.type == NodeType.TRANSFORM:
            # Transform data using config
            transform_type = node.config.get("transform_type", "passthrough")
            input_data = context.get("input", {})
            
            if transform_type == "passthrough":
                return {"transformed": input_data}
            elif transform_type == "map":
                mapping = node.config.get("mapping", {})
                return {k: input_data.get(v) for k, v in mapping.items()}
            else:
                return {"transformed": input_data}
        
        elif node.type == NodeType.DELAY:
            delay_seconds = node.config.get("seconds", 1)
            await asyncio.sleep(delay_seconds)
            return {"delayed": delay_seconds}
        
        elif node.type == NodeType.CONDITION:
            condition_expr = node.config.get("expression", "true")
            # Simple condition evaluation (in production, use safe eval)
            result = condition_expr.lower() == "true"
            return {"condition_result": result}
        
        elif node.type == NodeType.PARALLEL:
            # Execute parallel branches
            branch_ids = node.config.get("branches", [])
            results = {}
            for branch_id in branch_ids:
                results[branch_id] = context.get(branch_id, {})
            return {"parallel_results": results}
        
        else:
            return {"status": "executed", "type": node.type}
    
    async def execute_workflow(
        self,
        workflow: Workflow,
        input_data: Optional[Dict[str, Any]] = None,
        variables: Optional[Dict[str, Any]] = None,
    ) -> WorkflowExecution:
        """
        Execute a complete workflow.
        
        Args:
            workflow: The workflow to execute
            input_data: Input data for the workflow
            variables: Runtime variables
            
        Returns:
            WorkflowExecution record
        """
        logger.info(f"Starting workflow execution: {workflow.name}")
        
        # Create execution record
        execution = WorkflowExecution(
            workflow_id=workflow.id,
            status=NodeStatus.RUNNING,
            started_at=datetime.utcnow(),
        )
        self._active_executions[execution.id] = execution
        
        # Initialize context
        context: Dict[str, Any] = {
            "input": input_data or {},
            "variables": {**workflow.variables, **(variables or {})},
            "results": {},
        }
        
        await self._notify_callbacks("workflow_started", {
            "execution_id": execution.id,
            "workflow_id": workflow.id,
            "workflow_name": workflow.name,
        })
        
        try:
            # Get topological order
            execution_order = workflow.topological_sort()
            
            # Execute nodes in order
            for node_id in execution_order:
                node = workflow.get_node(node_id)
                if not node:
                    continue
                
                # Check dependencies
                incoming_edges = workflow.get_incoming_edges(node_id)
                dependencies_met = True
                
                for edge in incoming_edges:
                    source_node = workflow.get_node(edge.source)
                    if source_node and source_node.status != NodeStatus.SUCCESS:
                        if edge.condition:
                            # Conditional dependency
                            pass
                        else:
                            dependencies_met = False
                            break
                
                if not dependencies_met:
                    node.status = NodeStatus.SKIPPED
                    execution.node_states[node_id] = NodeStatus.SKIPPED
                    continue
                
                # Get input from previous nodes
                node_input = {}
                for edge in incoming_edges:
                    source_node = workflow.get_node(edge.source)
                    if source_node and source_node.result:
                        node_input.update(source_node.result)
                
                context["input"] = node_input
                
                # Execute node
                try:
                    result = await self.execute_node(node, context, workflow)
                    context["results"][node_id] = result
                    execution.results[node_id] = result
                    execution.node_states[node_id] = NodeStatus.SUCCESS
                    
                except Exception as e:
                    execution.node_states[node_id] = NodeStatus.FAILED
                    execution.errors[node_id] = str(e)
                    
                    # Check if we should continue on error
                    if node.config.get("continue_on_error", False):
                        continue
                    else:
                        raise
            
            # Mark execution complete
            execution.status = NodeStatus.SUCCESS
            execution.completed_at = datetime.utcnow()
            
            await self._notify_callbacks("workflow_completed", {
                "execution_id": execution.id,
                "workflow_id": workflow.id,
                "status": "success",
            })
            
        except Exception as e:
            execution.status = NodeStatus.FAILED
            execution.completed_at = datetime.utcnow()
            
            await self._notify_callbacks("workflow_failed", {
                "execution_id": execution.id,
                "workflow_id": workflow.id,
                "error": str(e),
            })
            
            logger.error(f"Workflow execution failed: {e}")
        
        finally:
            if execution.id in self._active_executions:
                del self._active_executions[execution.id]
        
        return execution
    
    async def stop_execution(self, execution_id: str) -> bool:
        """Stop a running execution."""
        if execution_id in self._active_executions:
            execution = self._active_executions[execution_id]
            execution.status = NodeStatus.FAILED
            execution.completed_at = datetime.utcnow()
            return True
        return False
    
    def get_execution(self, execution_id: str) -> Optional[WorkflowExecution]:
        """Get an execution by ID."""
        return self._active_executions.get(execution_id)
