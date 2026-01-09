# Real-Time Collaborative Text Editor

A server-authoritative real-time collaborative text editor built with FastAPI, PostgreSQL, WebSockets, and React.

## Features
- Real-time multi-user editing using WebSockets
- Optimistic Concurrency Control (OCC) with versioning
- Strong consistency enforced at the database level
- Immutable activity log for auditability
- Deterministic conflict detection and resolution
- REST + WebSocket hybrid architecture

## Tech Stack
- Backend: FastAPI, PostgreSQL, SQLAlchemy
- Frontend: React
- Real-time: WebSockets
- Database: PostgreSQL

## High-Level Architecture
- REST APIs for durable state and history
- WebSockets for low-latency collaboration
- Server as single source of truth
- Database enforces correctness

## Known Limitations
- Document-level updates (no block-level merging)
- No offline-first support

## Future Improvements
- Block-level updates to reduce conflicts
- Authentication and access control
- Redis-based WebSocket fan-out
