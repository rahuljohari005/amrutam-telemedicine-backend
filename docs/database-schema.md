# Database Schema

## Core tables

- hcp
- interaction
- interaction_history
- products
- samples
- materials
- followups
- agent_logs
- users

The initial implementation uses a normalized `interactions` table with JSON-backed topic and product lists to support rapid development while preserving a production-ready foundation.
