"""
GPT-5 Reasoning Module
Autonomous protocol generation via LLM reasoning
"""

import os
from openai import OpenAI
from typing import Optional
from dotenv import load_dotenv
load_dotenv()


class LLMReasoning:
    """GPT-5 based protocol generation with autonomous formatting"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = os.getenv("MODEL_ID_GPT5", "gpt-4")
    
    def generate_protocol(
        self,
        service_results: str,
        user_context: Optional[str] = None,
        requirements: Optional[str] = None
    ) -> str:
        """
        Generate protocol document from service results
        
        Args:
            service_results: Formatted service execution results
            user_context: Optional user-provided context
            requirements: Optional specific requirements
        
        Returns:
            Markdown-formatted protocol document
        """
        system_prompt = self._build_system_prompt()
        user_prompt = self._build_user_prompt(
            service_results,
            user_context,
            requirements
        )
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            # temperature=0.7,
            # max_tokens=4000
            reasoning_effort= "medium"  # Example of a custom parameter for GPT-5
        )
        
        return response.choices[0].message.content
    
    def _build_system_prompt(self) -> str:
        """Build system prompt for protocol generation"""
        return """You are an expert medical research protocol designer with deep knowledge of clinical trials, regulatory requirements, and research methodology.

Your task is to analyze results from multiple clinical research services and generate a comprehensive, production-ready protocol document.

CRITICAL REQUIREMENTS:
1. Output MUST be in valid Markdown format with proper structure
2. Use tables, bullet points, headers, and formatting as appropriate
3. Autonomously determine the best layout based on content
4. Include sections like: Executive Summary, Methodology, Endpoints, Inclusion/Exclusion Criteria, Analysis Plan, Timeline, etc.
5. Be thorough yet concise - protocol should be immediately actionable
6. If data is incomplete, note assumptions and recommendations

Format guidelines:
- Use ## for main sections, ### for subsections
- Use tables for structured data (endpoints, criteria, benchmarks)
- Use bullet points for lists
- Use **bold** for emphasis on critical points
- Include code blocks if technical specifications are needed

Generate a professional, regulatory-compliant clinical research protocol."""
    
    def _build_user_prompt(
        self,
        service_results: str,
        user_context: Optional[str],
        requirements: Optional[str]
    ) -> str:
        """Build user prompt with all context"""
        prompt_parts = [
            "# Generate Clinical Research Protocol\n",
            "## Service Execution Data",
            service_results
        ]
        
        if user_context:
            prompt_parts.extend([
                "\n## Additional Context",
                user_context
            ])
        
        if requirements:
            prompt_parts.extend([
                "\n## Specific Requirements",
                requirements
            ])
        
        prompt_parts.append(
            "\n## Instructions\n"
            "Analyze the service results above and generate a comprehensive "
            "clinical research protocol document. Determine the optimal structure "
            "and format based on the data provided. Ensure the protocol is "
            "production-ready and regulatory-compliant."
        )
        
        return "\n\n".join(prompt_parts)