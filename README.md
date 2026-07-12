# AI-First CRM

AI-First CRM is a production-grade HCP interaction logging platform for pharmaceutical sales teams. It combines a polished React experience with FastAPI services and a LangGraph-powered AI assistant for structured summaries and follow-up recommendations.

## Architecture

- Frontend: React 19 + TypeScript + Redux Toolkit + Tailwind CSS + React Hook Form + Zod
- Backend: FastAPI + SQLAlchemy + Pydantic + PostgreSQL
- AI: LangGraph with tool-oriented workflows and structured responses
- Infrastructure: Docker + Docker Compose

## Quick start

1. Install frontend dependencies: `cd frontend && npm install`
2. Install backend dependencies: `cd backend && pip install -r requirements.txt`
3. Start PostgreSQL via Docker: `docker compose up -d db`
4. Start the backend: `cd backend && uvicorn app.main:app --reload --port 8000`
5. Start the frontend: `cd frontend && npm run dev`

## Demo flow

- Open the dashboard and create a new HCP interaction.
- Use the structured form to capture the meeting details.
- Use the AI panel to generate follow-up recommendations.
- Review the interaction timeline and saved records.
