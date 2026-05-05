"""
Data Ingestion Module
Handles multi-format data ingestion and string conversion
"""

import json
import csv
from io import StringIO
from typing import Any, Dict


class DataIngestion:
    """Convert various data formats to string for LLM processing"""
    
    @staticmethod
    def ingest(data: Any, data_type: str = "auto") -> str:
        """
        Convert input data to string format
        
        Args:
            data: Input data (dict, list, str, bytes)
            data_type: Format hint (auto, json, csv, text)
        
        Returns:
            String representation of data
        """
        if data_type == "auto":
            data_type = DataIngestion._detect_type(data)
        
        handlers = {
            "json": DataIngestion._handle_json,
            "csv": DataIngestion._handle_csv,
            "text": DataIngestion._handle_text,
        }
        
        handler = handlers.get(data_type, DataIngestion._handle_text)
        return handler(data)
    
    @staticmethod
    def _detect_type(data: Any) -> str:
        """Auto-detect data type"""
        if isinstance(data, (dict, list)):
            return "json"
        if isinstance(data, str):
            if data.strip().startswith(("{", "[")):
                return "json"
            if "," in data and "\n" in data:
                return "csv"
        return "text"
    
    @staticmethod
    def _handle_json(data: Any) -> str:
        """Convert JSON/dict/list to formatted string"""
        if isinstance(data, str):
            try:
                data = json.loads(data)
            except json.JSONDecodeError:
                return data
        return json.dumps(data, indent=2)
    
    @staticmethod
    def _handle_csv(data: Any) -> str:
        """Convert CSV to formatted string"""
        if isinstance(data, str):
            return data
        
        if isinstance(data, list):
            output = StringIO()
            if data and isinstance(data[0], dict):
                writer = csv.DictWriter(output, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data)
            else:
                writer = csv.writer(output)
                writer.writerows(data)
            return output.getvalue()
        
        return str(data)
    
    @staticmethod
    def _handle_text(data: Any) -> str:
        """Convert to plain text"""
        if isinstance(data, bytes):
            return data.decode('utf-8', errors='ignore')
        return str(data)
    
    @staticmethod
    def prepare_payload(input_data: Dict[str, Any], service_name: str) -> Dict[str, Any]:
        """
        Prepare payload for service endpoint
        
        Args:
            input_data: Raw input data
            service_name: Target service name
        
        Returns:
            Formatted payload for the service
        """
        # Convert input to string if needed
        if isinstance(input_data, dict) and "query" not in input_data:
            input_data = {"query": DataIngestion.ingest(input_data)}
        
        return input_data