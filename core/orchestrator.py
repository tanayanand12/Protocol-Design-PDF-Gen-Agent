"""
Service Orchestrator Module
Calls service endpoints and aggregates results
"""

import asyncio
import aiohttp
from typing import Dict, List, Any, Optional
from config.service_registry import ServiceRegistry, ServiceConfig


class ServiceOrchestrator:
    """Orchestrates calls to multiple service endpoints"""
    
    def __init__(self, registry: ServiceRegistry):
        self.registry = registry
        self.timeout = aiohttp.ClientTimeout(total=60)
    
    async def execute_service(
        self,
        service: ServiceConfig,
        payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute a single service call
        
        Returns:
            Dict with service name, status, and response
        """
        try:
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.post(
                    service.full_url,
                    json=payload,
                    headers={"Content-Type": "application/json"}
                ) as response:
                    result = await response.json()
                    
                    return {
                        "service": service.name,
                        "status": "success",
                        "data": result,
                        "url": service.full_url
                    }
        except Exception as e:
            return {
                "service": service.name,
                "status": "error",
                "error": str(e),
                "url": service.full_url
            }
    
    async def orchestrate(
        self,
        service_names: Optional[List[str]],
        payloads: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Orchestrate multiple service calls
        
        Args:
            service_names: List of services to call (None = all enabled)
            payloads: Input payloads per service
        
        Returns:
            Aggregated results from all services
        """
        # Determine which services to call
        if service_names:
            services = [
                self.registry.get_service(name)
                for name in service_names
                if self.registry.get_service(name) and 
                   self.registry.get_service(name).enabled
            ]
        else:
            services = self.registry.get_enabled_services()
        
        # Execute all service calls concurrently
        tasks = []
        for service in services:
            payload = payloads.get(service.name, payloads.get("default", {}))
            tasks.append(self.execute_service(service, payload))
        
        results = await asyncio.gather(*tasks)
        
        return {
            "total_services": len(results),
            "successful": sum(1 for r in results if r["status"] == "success"),
            "failed": sum(1 for r in results if r["status"] == "error"),
            "results": results
        }
    
    def format_results_for_llm(self, orchestration_result: Dict[str, Any]) -> str:
        """
        Format orchestration results for LLM consumption
        
        Returns:
            Formatted string representation
        """
        output = []
        output.append("# Service Execution Results\n")
        output.append(f"Total Services Called: {orchestration_result['total_services']}")
        output.append(f"Successful: {orchestration_result['successful']}")
        output.append(f"Failed: {orchestration_result['failed']}\n")
        
        for result in orchestration_result["results"]:
            output.append(f"\n## Service: {result['service']}")
            output.append(f"Endpoint: {result['url']}")
            output.append(f"Status: {result['status']}\n")
            
            if result["status"] == "success":
                import json
                output.append("```json")
                output.append(json.dumps(result["data"], indent=2))
                output.append("```")
            else:
                output.append(f"Error: {result.get('error', 'Unknown error')}")
        
        return "\n".join(output)