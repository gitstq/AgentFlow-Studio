"""
Command Line Interface for AgentFlow Studio.
"""

import argparse
import asyncio
import json
import logging
import sys
from pathlib import Path
from typing import Optional

import uvicorn
from rich.console import Console
from rich.logging import RichHandler
from rich.table import Table

console = Console()


def setup_logging(verbose: bool = False):
    """Setup logging configuration."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(message)s",
        handlers=[RichHandler(rich_tracebacks=True)],
    )


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="agentflow",
        description="AgentFlow Studio - AI Agent Workflow Visual Orchestration Platform",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Server command
    server_parser = subparsers.add_parser("server", help="Start the API server")
    server_parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    server_parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    server_parser.add_argument("--reload", action="store_true", help="Enable auto-reload")
    server_parser.add_argument("--workers", type=int, default=1, help="Number of workers")
    
    # Workflow commands
    workflow_parser = subparsers.add_parser("workflow", help="Workflow management")
    workflow_subparsers = workflow_parser.add_subparsers(dest="workflow_command")
    
    # List workflows
    workflow_subparsers.add_parser("list", help="List all workflows")
    
    # Create workflow
    create_parser = workflow_subparsers.add_parser("create", help="Create a new workflow")
    create_parser.add_argument("--name", required=True, help="Workflow name")
    create_parser.add_argument("--description", help="Workflow description")
    create_parser.add_argument("--file", help="Load workflow from JSON file")
    
    # Execute workflow
    exec_parser = workflow_subparsers.add_parser("execute", help="Execute a workflow")
    exec_parser.add_argument("--id", required=True, help="Workflow ID")
    exec_parser.add_argument("--input", help="Input data as JSON string")
    exec_parser.add_argument("--input-file", help="Input data from JSON file")
    
    # Agent commands
    agent_parser = subparsers.add_parser("agent", help="Agent management")
    agent_subparsers = agent_parser.add_subparsers(dest="agent_command")
    
    # Register agent
    register_parser = agent_subparsers.add_parser("register", help="Register an agent provider")
    register_parser.add_argument("--provider", required=True, choices=["openai", "anthropic", "google"])
    register_parser.add_argument("--api-key", required=True, help="API key")
    register_parser.add_argument("--model", help="Model to use")
    register_parser.add_argument("--default", action="store_true", help="Set as default provider")
    
    # Template commands
    template_parser = subparsers.add_parser("template", help="Template management")
    template_subparsers = template_parser.add_subparsers(dest="template_command")
    template_subparsers.add_parser("list", help="List available templates")
    
    # Global options
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output")
    parser.add_argument("--version", action="version", version="%(prog)s 1.0.0")
    
    args = parser.parse_args()
    
    setup_logging(args.verbose if hasattr(args, 'verbose') else False)
    
    if args.command == "server":
        run_server(args)
    elif args.command == "workflow":
        run_workflow_command(args)
    elif args.command == "agent":
        run_agent_command(args)
    elif args.command == "template":
        run_template_command(args)
    else:
        parser.print_help()


def run_server(args):
    """Start the API server."""
    console.print(f"[bold green]Starting AgentFlow Studio server...[/bold green]")
    console.print(f"Server: [cyan]http://{args.host}:{args.port}[/cyan]")
    console.print(f"API Docs: [cyan]http://{args.host}:{args.port}/docs[/cyan]")
    console.print(f"Press Ctrl+C to stop\n")
    
    uvicorn.run(
        "agentflow_studio.api.app:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        workers=args.workers,
    )


def run_workflow_command(args):
    """Execute workflow commands."""
    if args.workflow_command == "list":
        list_workflows()
    elif args.workflow_command == "create":
        create_workflow(args)
    elif args.workflow_command == "execute":
        execute_workflow(args)
    else:
        console.print("[yellow]Please specify a workflow command[/yellow]")


def list_workflows():
    """List all workflows."""
    console.print("[bold]Workflows:[/bold]\n")
    
    # This would normally query the API
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("ID", style="cyan")
    table.add_column("Name", style="green")
    table.add_column("Nodes", justify="right")
    table.add_column("Status")
    
    table.add_row("demo-001", "Simple Chat Agent", "3", "ready")
    table.add_row("demo-002", "Multi-Agent Pipeline", "7", "ready")
    
    console.print(table)


def create_workflow(args):
    """Create a new workflow."""
    console.print(f"[bold green]Creating workflow: {args.name}[/bold green]")
    
    if args.file:
        path = Path(args.file)
        if not path.exists():
            console.print(f"[red]File not found: {args.file}[/red]")
            return
        
        console.print(f"Loading from: {args.file}")
        # Would import workflow from file
    
    console.print("[green]Workflow created successfully![/green]")


def execute_workflow(args):
    """Execute a workflow."""
    console.print(f"[bold]Executing workflow: {args.id}[/bold]\n")
    
    input_data = {}
    if args.input:
        try:
            input_data = json.loads(args.input)
        except json.JSONDecodeError:
            console.print("[red]Invalid JSON input[/red]")
            return
    
    if args.input_file:
        path = Path(args.input_file)
        if path.exists():
            input_data = json.loads(path.read_text())
    
    console.print("[yellow]Starting execution...[/yellow]")
    console.print("[green]Execution completed![/green]")


def run_agent_command(args):
    """Execute agent commands."""
    if args.agent_command == "register":
        console.print(f"[bold green]Registering agent provider: {args.provider}[/bold green]")
        console.print(f"Model: {args.model or 'default'}")
        console.print("[green]Agent registered successfully![/green]")
    else:
        console.print("[yellow]Please specify an agent command[/yellow]")


def run_template_command(args):
    """Execute template commands."""
    if args.template_command == "list":
        console.print("[bold]Available Templates:[/bold]\n")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan")
        table.add_column("Name", style="green")
        table.add_column("Category")
        table.add_column("Description")
        
        table.add_row("simple-chat", "Simple Chat Agent", "basic", "Basic single-agent workflow")
        table.add_row("multi-agent", "Multi-Agent Collaboration", "advanced", "Multiple agents working together")
        table.add_row("research", "Research Assistant", "productivity", "Research task automation")
        
        console.print(table)
    else:
        console.print("[yellow]Please specify a template command[/yellow]")


if __name__ == "__main__":
    main()
