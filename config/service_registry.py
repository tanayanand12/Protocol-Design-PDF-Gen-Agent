"""
Service Registry Module
Manages configurable service endpoints and their metadata
"""

from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class ServiceConfig:
    name: str
    base_url: str
    endpoint: str
    enabled: bool = True
    include_input: bool = True
    
    @property
    def full_url(self) -> str:
        return f"{self.base_url}/{self.endpoint}"


class ServiceRegistry:
    """Central registry for managing service configurations"""
    
    def __init__(self):
        self._services: Dict[str, ServiceConfig] = {}
        self._initialize_default_services()
    
    def _initialize_default_services(self):
        """Initialize with example services"""
        default_services = [
            ServiceConfig(
                name="benchmark",
                base_url="https://clinical-trial-benchmark-508047128875.europe-west1.run.app",
                endpoint="query"
            ),
            ServiceConfig(
                name="inclusion",
                base_url="https://clinical-trial-inclusion-exclusion-508047128875.europe-west1.run.app",
                endpoint="query"
            ),
            ServiceConfig(
                name="endpoint_prediction",
                base_url="https://clinical-trials-endpoint-prediction-508047128875.europe-west1.run.app",
                endpoint="predict"
            ),
            ServiceConfig(
                name="agentic_pipeline",
                base_url="https://agentic-pipeline-clinical-508047128875.us-central1.run.app",
                endpoint="query"
            )
        ]
        
        for service in default_services:
            self._services[service.name] = service
    
    def register_service(self, service: ServiceConfig):
        """Add or update a service"""
        self._services[service.name] = service
    
    def get_service(self, name: str) -> Optional[ServiceConfig]:
        """Retrieve service by name"""
        return self._services.get(name)
    
    def get_enabled_services(self) -> List[ServiceConfig]:
        """Get all enabled services"""
        return [s for s in self._services.values() if s.enabled]
    
    def toggle_service(self, name: str, enabled: bool):
        """Enable/disable a service"""
        if name in self._services:
            self._services[name].enabled = enabled
    
    def toggle_input_forwarding(self, name: str, include: bool):
        """Toggle input forwarding for a service"""
        if name in self._services:
            self._services[name].include_input = include
    
    def list_services(self) -> List[str]:
        """List all registered service names"""
        return list(self._services.keys())