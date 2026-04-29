# Venue Search Service

A Python service that provides intelligent venue search using LLM integration with your existing venue API.

## Features

- Natural language venue search
- LLM-powered recommendations
- RESTful API endpoints
- Caching for performance
- Configurable LLM providers (OpenAI, Anthropic)

## Setup

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create `.env` file:
```bash
cp .env.example .env
```

4. Configure environment variables in `.env`

5. Run the service:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

- `POST /search` - Search venues with natural language
- `GET /health` - Health check
- `GET /docs` - API documentation (Swagger UI)

## Environment Variables

- `VENUE_API_URL` - Your existing venue API endpoint
- `OPENAI_API_KEY` - OpenAI API key (optional)
- `ANTHROPIC_API_KEY` - Anthropic API key (optional)
- `LLM_PROVIDER` - "openai" or "anthropic"
- `REDIS_URL` - Redis connection string (optional, for caching)
