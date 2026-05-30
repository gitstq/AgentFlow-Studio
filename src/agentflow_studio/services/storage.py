"""
Storage Service - Persistent storage for workflows and executions.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import aiosqlite

from agentflow_studio.models.workflow import Workflow, WorkflowExecution

logger = logging.getLogger(__name__)


class StorageService:
    """
    Persistent storage service using SQLite.
    
    Stores workflows, executions, and configuration data.
    """
    
    def __init__(self, db_path: str = "agentflow.db"):
        self.db_path = db_path
        self._db: Optional[aiosqlite.Connection] = None
    
    async def initialize(self) -> None:
        """Initialize the database schema."""
        self._db = await aiosqlite.connect(self.db_path)
        
        await self._db.executescript("""
            CREATE TABLE IF NOT EXISTS workflows (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT,
                data TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            
            CREATE TABLE IF NOT EXISTS executions (
                id TEXT PRIMARY KEY,
                workflow_id TEXT NOT NULL,
                status TEXT NOT NULL,
                started_at TEXT,
                completed_at TEXT,
                results TEXT,
                errors TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (workflow_id) REFERENCES workflows(id)
            );
            
            CREATE TABLE IF NOT EXISTS config (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            
            CREATE INDEX IF NOT EXISTS idx_executions_workflow ON executions(workflow_id);
            CREATE INDEX IF NOT EXISTS idx_executions_status ON executions(status);
        """)
        
        await self._db.commit()
        logger.info(f"Database initialized: {self.db_path}")
    
    async def close(self) -> None:
        """Close the database connection."""
        if self._db:
            await self._db.close()
            self._db = None
    
    # Workflow operations
    
    async def save_workflow(self, workflow: Workflow) -> None:
        """Save a workflow to the database."""
        if not self._db:
            raise RuntimeError("Database not initialized")
        
        await self._db.execute(
            """
            INSERT OR REPLACE INTO workflows (id, name, description, data, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                workflow.id,
                workflow.name,
                workflow.description,
                workflow.model_dump_json(),
                workflow.created_at.isoformat(),
                workflow.updated_at.isoformat(),
            )
        )
        await self._db.commit()
        logger.debug(f"Saved workflow: {workflow.id}")
    
    async def get_workflow(self, workflow_id: str) -> Optional[Workflow]:
        """Get a workflow by ID."""
        if not self._db:
            raise RuntimeError("Database not initialized")
        
        async with self._db.execute(
            "SELECT data FROM workflows WHERE id = ?", (workflow_id,)
        ) as cursor:
            row = await cursor.fetchone()
            if row:
                return Workflow.model_validate_json(row[0])
        return None
    
    async def list_workflows(self, limit: int = 100, offset: int = 0) -> List[Workflow]:
        """List all workflows."""
        if not self._db:
            raise RuntimeError("Database not initialized")
        
        workflows = []
        async with self._db.execute(
            "SELECT data FROM workflows ORDER BY updated_at DESC LIMIT ? OFFSET ?",
            (limit, offset)
        ) as cursor:
            async for row in cursor:
                workflows.append(Workflow.model_validate_json(row[0]))
        return workflows
    
    async def delete_workflow(self, workflow_id: str) -> bool:
        """Delete a workflow."""
        if not self._db:
            raise RuntimeError("Database not initialized")
        
        cursor = await self._db.execute(
            "DELETE FROM workflows WHERE id = ?", (workflow_id,)
        )
        await self._db.commit()
        return cursor.rowcount > 0
    
    # Execution operations
    
    async def save_execution(self, execution: WorkflowExecution) -> None:
        """Save an execution record."""
        if not self._db:
            raise RuntimeError("Database not initialized")
        
        await self._db.execute(
            """
            INSERT OR REPLACE INTO executions 
            (id, workflow_id, status, started_at, completed_at, results, errors, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                execution.id,
                execution.workflow_id,
                execution.status,
                execution.started_at.isoformat() if execution.started_at else None,
                execution.completed_at.isoformat() if execution.completed_at else None,
                json.dumps(execution.results),
                json.dumps(execution.errors),
                datetime.utcnow().isoformat(),
            )
        )
        await self._db.commit()
        logger.debug(f"Saved execution: {execution.id}")
    
    async def get_execution(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """Get an execution by ID."""
        if not self._db:
            raise RuntimeError("Database not initialized")
        
        async with self._db.execute(
            "SELECT * FROM executions WHERE id = ?", (execution_id,)
        ) as cursor:
            row = await cursor.fetchone()
            if row:
                return {
                    "id": row[0],
                    "workflow_id": row[1],
                    "status": row[2],
                    "started_at": row[3],
                    "completed_at": row[4],
                    "results": json.loads(row[5]) if row[5] else {},
                    "errors": json.loads(row[6]) if row[6] else {},
                }
        return None
    
    async def list_executions(
        self, workflow_id: Optional[str] = None, limit: int = 100
    ) -> List[Dict[str, Any]]:
        """List executions, optionally filtered by workflow."""
        if not self._db:
            raise RuntimeError("Database not initialized")
        
        executions = []
        
        if workflow_id:
            query = "SELECT * FROM executions WHERE workflow_id = ? ORDER BY created_at DESC LIMIT ?"
            params = (workflow_id, limit)
        else:
            query = "SELECT * FROM executions ORDER BY created_at DESC LIMIT ?"
            params = (limit,)
        
        async with self._db.execute(query, params) as cursor:
            async for row in cursor:
                executions.append({
                    "id": row[0],
                    "workflow_id": row[1],
                    "status": row[2],
                    "started_at": row[3],
                    "completed_at": row[4],
                    "results": json.loads(row[5]) if row[5] else {},
                    "errors": json.loads(row[6]) if row[6] else {},
                })
        
        return executions
    
    # Config operations
    
    async def get_config(self, key: str, default: Any = None) -> Any:
        """Get a configuration value."""
        if not self._db:
            raise RuntimeError("Database not initialized")
        
        async with self._db.execute(
            "SELECT value FROM config WHERE key = ?", (key,)
        ) as cursor:
            row = await cursor.fetchone()
            if row:
                return json.loads(row[0])
        return default
    
    async def set_config(self, key: str, value: Any) -> None:
        """Set a configuration value."""
        if not self._db:
            raise RuntimeError("Database not initialized")
        
        await self._db.execute(
            """
            INSERT OR REPLACE INTO config (key, value, updated_at)
            VALUES (?, ?, ?)
            """,
            (key, json.dumps(value), datetime.utcnow().isoformat())
        )
        await self._db.commit()
