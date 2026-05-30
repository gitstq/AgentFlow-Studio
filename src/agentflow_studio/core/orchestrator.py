"""
Agent Orchestrator - Manage multiple AI agent providers and coordinate execution.
"""

import asyncio
import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from agentflow_studio.models.workflow import AgentProvider, WorkflowNode

logger = logging.getLogger(__name__)


class BaseAgentClient(ABC):
    """Abstract base class for agent clients."""
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key
        self.model = model
    
    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """Generate a response from the agent."""
        pass
    
    @abstractmethod
    async def stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        **kwargs,
    ):
        """Stream response from the agent."""
        pass


class OpenAIClient(BaseAgentClient):
    """OpenAI GPT client."""
    
    DEFAULT_MODEL = "gpt-4o"
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        super().__init__(api_key, model or self.DEFAULT_MODEL)
        self._client = None
    
    async def _get_client(self):
        if self._client is None:
            from openai import AsyncOpenAI
            self._client = AsyncOpenAI(api_key=self.api_key)
        return self._client
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """Generate response using OpenAI API."""
        client = await self._get_client()
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        response = await client.chat.completions.create(
            model=self.model,
            messages=messages,
            **kwargs,
        )
        
        return {
            "content": response.choices[0].message.content,
            "model": response.model,
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
            },
        }
    
    async def stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        **kwargs,
    ):
        """Stream response from OpenAI API."""
        client = await self._get_client()
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        stream = await client.chat.completions.create(
            model=self.model,
            messages=messages,
            stream=True,
            **kwargs,
        )
        
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content


class AnthropicClient(BaseAgentClient):
    """Anthropic Claude client."""
    
    DEFAULT_MODEL = "claude-sonnet-4-20250514"
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        super().__init__(api_key, model or self.DEFAULT_MODEL)
        self._client = None
    
    async def _get_client(self):
        if self._client is None:
            from anthropic import AsyncAnthropic
            self._client = AsyncAnthropic(api_key=self.api_key)
        return self._client
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """Generate response using Anthropic API."""
        client = await self._get_client()
        
        params = {
            "model": self.model,
            "max_tokens": kwargs.get("max_tokens", 4096),
            "messages": [{"role": "user", "content": prompt}],
        }
        
        if system_prompt:
            params["system"] = system_prompt
        
        response = await client.messages.create(**params)
        
        return {
            "content": response.content[0].text,
            "model": response.model,
            "usage": {
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens,
            },
        }
    
    async def stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        **kwargs,
    ):
        """Stream response from Anthropic API."""
        client = await self._get_client()
        
        params = {
            "model": self.model,
            "max_tokens": kwargs.get("max_tokens", 4096),
            "messages": [{"role": "user", "content": prompt}],
        }
        
        if system_prompt:
            params["system"] = system_prompt
        
        async with client.messages.stream(**params) as stream:
            async for text in stream.text_stream:
                yield text


class GoogleClient(BaseAgentClient):
    """Google Gemini client."""
    
    DEFAULT_MODEL = "gemini-2.0-flash"
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        super().__init__(api_key, model or self.DEFAULT_MODEL)
        self._client = None
    
    async def _get_client(self):
        if self._client is None:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            self._client = genai.GenerativeModel(self.model)
        return self._client
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """Generate response using Google Gemini API."""
        client = await self._get_client()
        
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"
        
        response = await client.generate_content_async(full_prompt)
        
        return {
            "content": response.text,
            "model": self.model,
            "usage": {
                "prompt_tokens": response.usage_metadata.prompt_token_count,
                "completion_tokens": response.usage_metadata.candidates_token_count,
                "total_tokens": response.usage_metadata.total_token_count,
            },
        }
    
    async def stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        **kwargs,
    ):
        """Stream response from Google Gemini API."""
        client = await self._get_client()
        
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"
        
        response = await client.generate_content_async(full_prompt, stream=True)
        
        async for chunk in response:
            if chunk.text:
                yield chunk.text


class AgentOrchestrator:
    """
    Orchestrates multiple AI agent providers.
    
    Manages agent clients, handles provider selection,
    and coordinates multi-agent workflows.
    """
    
    def __init__(self):
        self._clients: Dict[AgentProvider, BaseAgentClient] = {}
        self._default_provider: Optional[AgentProvider] = None
    
    def register_client(
        self,
        provider: AgentProvider,
        client: BaseAgentClient,
        set_default: bool = False,
    ) -> None:
        """Register an agent client for a provider."""
        self._clients[provider] = client
        if set_default or self._default_provider is None:
            self._default_provider = provider
        logger.info(f"Registered client for provider: {provider}")
    
    def get_client(self, provider: AgentProvider) -> Optional[BaseAgentClient]:
        """Get the client for a provider."""
        return self._clients.get(provider)
    
    async def execute_agent_node(
        self,
        node: WorkflowNode,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Execute an agent node.
        
        Args:
            node: The agent node to execute
            context: Execution context
            
        Returns:
            Agent execution result
        """
        if not node.agent_provider:
            raise ValueError(f"Node {node.id} has no agent provider configured")
        
        client = self._clients.get(node.agent_provider)
        if not client:
            raise ValueError(f"No client registered for provider: {node.agent_provider}")
        
        # Build prompt from node config and context
        prompt = node.agent_prompt or node.config.get("prompt", "")
        
        # Substitute context variables
        for key, value in context.get("variables", {}).items():
            prompt = prompt.replace(f"{{{{{key}}}}}", str(value))
        
        # Substitute previous results
        for key, value in context.get("results", {}).items():
            if isinstance(value, dict):
                for sub_key, sub_value in value.items():
                    prompt = prompt.replace(f"{{{{{key}.{sub_key}}}}}", str(sub_value))
        
        # Generate response
        result = await client.generate(
            prompt=prompt,
            system_prompt=node.config.get("system_prompt"),
            context=context,
            temperature=node.config.get("temperature", 0.7),
            max_tokens=node.config.get("max_tokens", 4096),
        )
        
        return {
            "agent_response": result["content"],
            "model": result.get("model"),
            "usage": result.get("usage", {}),
        }
    
    async def execute_parallel_agents(
        self,
        nodes: List[WorkflowNode],
        context: Dict[str, Any],
    ) -> Dict[str, Dict[str, Any]]:
        """
        Execute multiple agent nodes in parallel.
        
        Args:
            nodes: List of agent nodes to execute
            context: Execution context
            
        Returns:
            Dict mapping node IDs to results
        """
        tasks = [
            self.execute_agent_node(node, context)
            for node in nodes
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        output = {}
        for node, result in zip(nodes, results):
            if isinstance(result, Exception):
                output[node.id] = {
                    "error": str(result),
                    "status": "failed",
                }
            else:
                output[node.id] = result
        
        return output
    
    def get_available_providers(self) -> List[AgentProvider]:
        """Get list of available providers."""
        return list(self._clients.keys())
    
    def get_default_provider(self) -> Optional[AgentProvider]:
        """Get the default provider."""
        return self._default_provider
