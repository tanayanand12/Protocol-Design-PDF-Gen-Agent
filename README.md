# Clinical Protocol Generator - Production System

## Project Structure

```
clinical-protocol-generator/
├── config/
│   ├── __init__.py
│   └── service_registry.py      # Service configuration management
├── core/
│   ├── __init__.py
│   ├── data_ingestion.py        # Multi-format data handling
│   ├── orchestrator.py          # Service endpoint orchestration
│   ├── llm_reasoning.py         # GPT-5 protocol generation
│   └── pdf_generator.py         # Markdown to PDF conversion
├── api/
│   ├── __init__.py
│   └── main.py                  # FastAPI gateway
├── .env.example                 # Example environment configuration
├── .gitignore                   # Ignore local files and secrets
├── CONTRIBUTING.md              # Contribution guidelines
├── LICENSE                      # MIT license
├── RELEASE_CHECKLIST.md         # Release preparation checklist
├── requirements.txt
└── README.md
```

## Module Functionality

### 1. **Service Registry** (`config/service_registry.py`)
- Manages configurable service endpoints
- Supports enable/disable per service
- Toggles input forwarding independently
- Extensible for new services

### 2. **Data Ingestion** (`core/data_ingestion.py`)
- Converts JSON, CSV, text to string format
- Auto-detects data types
- Prepares payloads for service endpoints

### 3. **Service Orchestrator** (`core/orchestrator.py`)
- Calls multiple endpoints concurrently
- Aggregates results from all services
- Formats output for LLM consumption
- Handles errors gracefully

### 4. **LLM Reasoning** (`core/llm_reasoning.py`)
- GPT-5 based protocol generation
- Autonomous markdown structure determination
- Context-aware document creation
- Regulatory-compliant output

### 5. **PDF Generator** (`core/pdf_generator.py`)
- Lightweight markdown → PDF conversion
- No enforced formatting schema
- Temporary file management

### 6. **API Gateway** (`api/main.py`)
- Single `/generate-protocol` endpoint
- Orchestrates entire flow
- Returns downloadable PDF
- Preview endpoint for debugging

## Setup Instructions

### 1. Create `.env` file from the example
Copy `.env.example` to `.env` and fill in your own credentials.

```bash
copy .env.example .env
```

Then edit `.env` and replace placeholder values:

```env
OPENAI_API_KEY=your_openai_api_key_here
MODEL_ID_GPT5=gpt-5-2025-08-07
```

> Do not commit `.env` to Git. This project includes `.gitignore` to exclude local secrets and virtual environments.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the API
```bash
python -m api.main
```

Server runs at: `http://localhost:8037`

## API Usage

### Generate Protocol (Main Endpoint)
```bash
POST /generate-protocol
Content-Type: application/json

{
  "services": ["benchmark", "inclusion", "endpoint_prediction"],
  "input_payload": {
    "query": "Phase III cardiovascular trial for hypertension patients"
  },
  "user_context": "Focus on elderly population with comorbidities",
  "requirements": "Include adaptive design considerations",
  "protocol_name": "cardio_trial_2025",
  "service_toggles": {
    "benchmark": true,
    "agentic_pipeline": false
  },
  "input_forwarding": {
    "benchmark": true,
    "endpoint_prediction": false
  }
}
```

**Response**: Downloadable PDF file

### Preview Markdown (Debug)
```bash
POST /preview-markdown
```
Same request body, returns JSON with markdown and service results.

### List Services
```bash
GET /services
```

Returns all registered services and their configurations.

## Request Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `services` | List[str] | No | Service names to call (null = all enabled) |
| `input_payload` | Dict | Yes | Input data for services |
| `user_context` | str | No | Additional context for protocol |
| `requirements` | str | No | Specific requirements |
| `protocol_name` | str | No | Output filename base (default: "clinical_trial") |
| `service_toggles` | Dict | No | Enable/disable services for this request |
| `input_forwarding` | Dict | No | Toggle input per service |

## Adding New Services

```python
from config.service_registry import ServiceConfig

# In service_registry.py or via API extension
registry.register_service(
    ServiceConfig(
        name="new_service",
        base_url="https://your-service.run.app",
        endpoint="query",
        enabled=True,
        include_input=True
    )
)
```

## System Flow

```
1. API Request → Configuration Applied (toggles, forwarding)
2. Input Processing → Data Ingestion (JSON/CSV/text → string)
3. Service Calls → Orchestrator (concurrent async calls)
4. Result Aggregation → Formatted for LLM
5. GPT-5 Reasoning → Markdown protocol generation
6. PDF Conversion → markdown-pdf library
7. Response → Downloadable PDF file
```

## Production Deployment

### Docker Deployment
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8037
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8037"]
```

### Build & Run
```bash
docker build -t protocol-generator .
docker run -p 8037:8037 --env-file .env protocol-generator
```

### Cloud Run / Kubernetes
- Set environment variables via secrets
- Scale horizontally with replica sets
- Use health check endpoint: `GET /`

## Error Handling

- Service failures don't break the pipeline
- Partial results still generate protocols
- GPT-5 notes missing data in output
- PDF generation errors return 500 with details

## Extension Points

1. **New Services**: Add to `service_registry.py`
2. **Custom Formatters**: Extend `DataIngestion` class
3. **Alternative LLMs**: Modify `LLMReasoning` client
4. **PDF Styling**: Customize `PDFGenerator` templates
5. **Authentication**: Add middleware in `main.py`

## Performance

- Concurrent service calls via `asyncio`
- Timeout: 60 seconds per service
- Typical processing time: 30-90 seconds
- PDF generation: < 5 seconds

## Security

- API keys in environment variables only
- No hardcoded credentials
- Input validation via Pydantic
- HTTPS for production deployments

## License

This project is released under the MIT License. See `LICENSE` for full terms.

## Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on how to contribute to this project.
