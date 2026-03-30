# AI Customer Support Chatbot API

A production-style AI chatbot backend built with FastAPI, OpenAI, SQLAlchemy, JWT authentication, and SQLite.

## Features
- User registration and login
- JWT authentication
- Create multiple chat sessions
- Send messages to an OpenAI-powered chatbot
- Store conversation history in a database
- Session-specific history retrieval
- Simple per-user rate limiting
- Configurable system prompt
- Ready for GitHub and CV

## Project structure
- `app/main.py` - API routes
- `app/models.py` - database models
- `app/schemas.py` - request/response schemas
- `app/security.py` - password hashing and JWT
- `app/ai_service.py` - OpenAI integration
- `app/rate_limit.py` - simple in-memory rate limiter

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
# Windows:
# .venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open:
- http://127.0.0.1:8000/docs

## Main endpoints
- `POST /register`
- `POST /login`
- `POST /sessions`
- `GET /sessions`
- `POST /chat/{session_id}`
- `GET /chat/{session_id}/messages`
- `DELETE /sessions/{session_id}`

## CV description
Built an AI-powered customer support chatbot backend using FastAPI, OpenAI API, JWT authentication, SQLAlchemy, and SQLite, with session-based conversation history and rate limiting.
