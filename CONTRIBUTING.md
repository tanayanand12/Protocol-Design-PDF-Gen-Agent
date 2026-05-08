# Contributing to Protocol-Design-PDF-Gen-Agent

Thank you for your interest in contributing to the Clinical Protocol Generator! This document provides guidelines and information for contributors.

## Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/tanayanand12/Protocol-Design-PDF-Gen-Agent.git
   cd Protocol-Design-PDF-Gen-Agent
   ```

2. **Set up the environment**
   ```bash
   # Copy environment template
   cp .env.example .env
   
   # Edit .env with your API keys
   # OPENAI_API_KEY=your_key_here
   # MODEL_ID_GPT5=gpt-5-2025-08-07
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python -m api.main
   ```

## Development Guidelines

### Code Style
- Follow PEP 8 Python style guidelines
- Use type hints for function parameters and return values
- Write docstrings for all public functions and classes
- Keep functions focused and under 50 lines when possible

### Testing
- Test your changes locally before submitting
- Ensure the API starts without errors
- Test endpoint functionality with sample requests

### Commit Messages
- Use clear, descriptive commit messages
- Start with a verb (Add, Fix, Update, Remove, etc.)
- Reference issue numbers when applicable: `Fix #123: Handle edge case in data ingestion`

## How to Contribute

### Reporting Issues
- Use GitHub Issues to report bugs or request features
- Include detailed steps to reproduce bugs
- Provide sample input/output when applicable

### Submitting Pull Requests
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make your changes following the guidelines above
4. Test thoroughly
5. Commit with clear messages
6. Push to your fork
7. Create a Pull Request with a clear description

### Types of Contributions
- **Bug fixes**: Fix issues in existing code
- **Features**: Add new functionality
- **Documentation**: Improve README, add examples, fix typos
- **Tests**: Add or improve test coverage
- **Services**: Add new clinical research services to the registry

## Adding New Services

To add a new clinical research service:

1. **Define the service** in `config/service_registry.py`:
   ```python
   ServiceConfig(
       name="your_service",
       base_url="https://your-service-endpoint.com",
       endpoint="query",
       enabled=True,
       include_input=True
   )
   ```

2. **Update documentation** in README.md under "Adding New Services"

3. **Test the integration** with sample requests

## Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Help maintain a positive community

## Questions?

If you have questions about contributing, feel free to:
- Open a GitHub Discussion
- Comment on relevant issues
- Contact the maintainers

Thank you for contributing to making clinical protocol generation more accessible and efficient!