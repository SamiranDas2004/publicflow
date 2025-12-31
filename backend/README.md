# AI Social Media Agent

A LangGraph-powered social media content agent with human-in-the-loop approval for Twitter and LinkedIn.

## Features

- 🤖 AI-powered content generation using OpenAI GPT-4
- 🔄 LangGraph workflow for structured content creation
- 👥 Human-in-the-loop approval system
- 📅 Post scheduling with Celery and Redis
- 🐦 Twitter integration
- 💼 LinkedIn integration
- 🧠 Vector store for content context and learning
- 📊 Intent detection and platform-specific formatting

## Architecture

```
User Request → Intent Detection → Content Generation → Human Approval → Platform Posting
                     ↓                    ↓                 ↓              ↓
                LangGraph         OpenAI GPT-4        FastAPI        Twitter/LinkedIn
```

## Setup

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set up environment variables:**
```bash
cp .env.example .env
# Edit .env with your API keys
```

3. **Start Redis (for scheduling):**
```bash
redis-server
```

4. **Start Celery worker (for background tasks):**
```bash
celery -A app.services.scheduler.celery_app worker --loglevel=info
```

5. **Run the FastAPI server:**
```bash
uvicorn main:app --reload
```

## API Endpoints

### Content Generation
- `POST /post/generate` - Generate social media content
- `POST /post/approve/{post_id}` - Approve/reject generated content
- `GET /post/pending` - Get pending posts for approval

### Scheduling
- `POST /scheduler/schedule` - Schedule a post for later
- `DELETE /scheduler/cancel` - Cancel a scheduled post

### Health & Memory
- `GET /health/` - Health check
- `POST /memory/add` - Add content to vector store
- `GET /memory/search` - Search vector store

## Usage Example

1. **Generate content:**
```bash
curl -X POST "http://localhost:8000/post/generate" \
  -H "Content-Type: application/json" \
  -d '{"topic": "AI trends in 2024", "platform": "twitter"}'
```

2. **Approve and post:**
```bash
curl -X POST "http://localhost:8000/post/approve/post_1" \
  -H "Content-Type: application/json" \
  -d '{"approved": true}'
```

## Configuration

Key environment variables:
- `OPENAI_API_KEY` - OpenAI API key
- `TWITTER_*` - Twitter API credentials
- `LINKEDIN_*` - LinkedIn credentials
- `REDIS_URL` - Redis connection URL

## Development

The project uses:
- **FastAPI** for the REST API
- **LangGraph** for workflow orchestration
- **LangChain** for LLM integration
- **Celery** for background task scheduling
- **ChromaDB** for vector storage
- **Tweepy** for Twitter API
- **linkedin-api** for LinkedIn integration