"""
API Gateway
Single endpoint orchestration for protocol generation
"""

from dotenv import load_dotenv
load_dotenv() 

from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
import asyncio
import os

from config.service_registry import ServiceRegistry
from core.data_ingestion import DataIngestion
from core.orchestrator import ServiceOrchestrator
from core.llm_reasoning import LLMReasoning
from core.pdf_generator import PDFGenerator


app = FastAPI(title="Clinical Protocol Generator API")


class ProtocolRequest(BaseModel):
    """Request model for protocol generation"""
    services: Optional[List[str]] = Field(
        None,
        description="List of service names to call (None = all enabled)"
    )
    input_payload: Dict[str, Any] = Field(
        ...,
        description="Input data/query for services"
    )
    user_context: Optional[str] = Field(
        None,
        description="Additional context for protocol generation"
    )
    requirements: Optional[str] = Field(
        None,
        description="Specific protocol requirements"
    )
    protocol_name: str = Field(
        "clinical_trial",
        description="Base name for generated protocol"
    )
    service_toggles: Optional[Dict[str, bool]] = Field(
        None,
        description="Enable/disable specific services"
    )
    input_forwarding: Optional[Dict[str, bool]] = Field(
        None,
        description="Toggle input forwarding per service"
    )


# Initialize core components
registry = ServiceRegistry()
ingestion = DataIngestion()
orchestrator = ServiceOrchestrator(registry)
llm_reasoning = LLMReasoning()
pdf_generator = PDFGenerator()


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "operational",
        "service": "Clinical Protocol Generator",
        "version": "1.0.0"
    }


@app.get("/services")
async def list_services():
    """List all registered services"""
    services = registry.list_services()
    return {
        "total": len(services),
        "services": [
            {
                "name": name,
                "config": {
                    "url": registry.get_service(name).full_url,
                    "enabled": registry.get_service(name).enabled,
                    "input_forwarding": registry.get_service(name).include_input
                }
            }
            for name in services
        ]
    }


@app.post("/generate-protocol")
async def generate_protocol(request: ProtocolRequest):
    """
    Main endpoint: Generate clinical research protocol
    
    Flow:
    1. Apply configuration toggles
    2. Prepare payloads for services
    3. Call service endpoints (enabled only)
    4. Collect and format results
    5. Send to GPT-5 for protocol generation
    6. Convert markdown to PDF
    7. Return downloadable PDF
    """
    try:
        # Apply service toggles
        if request.service_toggles:
            for service_name, enabled in request.service_toggles.items():
                registry.toggle_service(service_name, enabled)
        
        # Apply input forwarding toggles
        if request.input_forwarding:
            for service_name, include in request.input_forwarding.items():
                registry.toggle_input_forwarding(service_name, include)
        
        # Prepare payloads for each service
        payloads = {}
        for service_name in (request.services or registry.list_services()):
            service = registry.get_service(service_name)
            if service and service.enabled:
                if service.include_input:
                    payloads[service_name] = ingestion.prepare_payload(
                        request.input_payload,
                        service_name
                    )
                else:
                    payloads[service_name] = {}
        
        # Execute service orchestration
        orchestration_result = await orchestrator.orchestrate(
            request.services,
            payloads
        )
        
        # Format results for LLM
        formatted_results = orchestrator.format_results_for_llm(
            orchestration_result
        )
        
        # Generate protocol via GPT-5
        markdown_protocol = llm_reasoning.generate_protocol(
            service_results=formatted_results,
            user_context=request.user_context,
            requirements=request.requirements
        )
        
        # Convert to PDF
        pdf_path = pdf_generator.generate_protocol_pdf(
            markdown_protocol,
            request.protocol_name
        )
        
        # Return PDF as downloadable file
        return FileResponse(
            pdf_path,
            media_type="application/pdf",
            filename=f"{request.protocol_name}_protocol.pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{request.protocol_name}_protocol.pdf"'
            }
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Protocol generation failed: {str(e)}"
        )


@app.post("/preview-markdown")
async def preview_markdown(request: ProtocolRequest):
    """
    Preview markdown before PDF conversion (for debugging)
    """
    try:
        # Follow same flow but return markdown instead of PDF
        if request.service_toggles:
            for service_name, enabled in request.service_toggles.items():
                registry.toggle_service(service_name, enabled)
        
        payloads = {}
        for service_name in (request.services or registry.list_services()):
            service = registry.get_service(service_name)
            if service and service.enabled:
                if service.include_input:
                    payloads[service_name] = ingestion.prepare_payload(
                        request.input_payload,
                        service_name
                    )
                else:
                    payloads[service_name] = {}
        
        orchestration_result = await orchestrator.orchestrate(
            request.services,
            payloads
        )
        
        formatted_results = orchestrator.format_results_for_llm(
            orchestration_result
        )
        
        markdown_protocol = llm_reasoning.generate_protocol(
            service_results=formatted_results,
            user_context=request.user_context,
            requirements=request.requirements
        )
        
        return {
            "markdown": markdown_protocol,
            "service_results": orchestration_result
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Preview generation failed: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8037)