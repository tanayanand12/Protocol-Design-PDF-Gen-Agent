"""
PDF Converter Module
Converts markdown to PDF using lightweight library
"""

from markdown_pdf import MarkdownPdf, Section
from typing import Optional
import tempfile
import os


class PDFGenerator:
    """Convert markdown protocol to PDF document"""
    
    @staticmethod
    def markdown_to_pdf(
        markdown_content: str,
        output_path: Optional[str] = None,
        title: str = "Clinical Research Protocol"
    ) -> str:
        """
        Convert markdown to PDF
        
        Args:
            markdown_content: Markdown formatted text
            output_path: Output file path (auto-generated if None)
            title: Document title
        
        Returns:
            Path to generated PDF file
        """
        if output_path is None:
            fd, output_path = tempfile.mkstemp(suffix=".pdf")
            os.close(fd)
        
        try:
            pdf = MarkdownPdf(toc_level=2)
            pdf.add_section(Section(markdown_content))
            pdf.meta["title"] = title
            pdf.meta["author"] = "Clinical Research Protocol Generator"
            pdf.save(output_path)
            
            return output_path
        
        except Exception as e:
            raise RuntimeError(f"PDF generation failed: {str(e)}")
    
    @staticmethod
    def generate_protocol_pdf(
        markdown_content: str,
        protocol_name: str = "protocol"
    ) -> str:
        """
        Generate protocol PDF with standardized naming
        
        Args:
            markdown_content: Protocol in markdown format
            protocol_name: Base name for the protocol file
        
        Returns:
            Path to generated PDF
        """
        output_dir = tempfile.gettempdir()
        output_path = os.path.join(
            output_dir,
            f"{protocol_name}_protocol.pdf"
        )
        
        return PDFGenerator.markdown_to_pdf(
            markdown_content,
            output_path,
            title=f"{protocol_name.title()} Clinical Research Protocol"
        )