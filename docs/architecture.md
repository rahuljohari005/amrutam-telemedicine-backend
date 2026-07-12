# Architecture Overview

The platform follows a layered design with clear frontend, backend, and AI orchestration boundaries.

## Frontend

- React Router powers navigation between the dashboard and the interaction logging experience.
- Redux Toolkit stores the current interaction draft and recent records.
- React Hook Form and Zod provide strict validation for the HCP form.

## Backend

- FastAPI exposes typed endpoints for interactions.
- SQLAlchemy models convert interaction data into PostgreSQL-ready records.
- Repository/service layering keeps persistence logic isolated from route handling.

## AI

- LangGraph composes an orchestration flow with parser, intent, tool, validation, and response steps.
- Tooling is designed for interaction logging, editing, insight retrieval, and follow-up generation.
