# System Architecture

## Overview

Voyager follows a modern, scalable architecture designed for high availability and real-time performance.


## Component Details
┌─────────────────────────────────────────────────────────────┐
│                        Client Layer                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │   Web App   │  │  Mobile App │  │  Third-party APIs   │  │
│  │  (Next.js)  │  │   (Future)  │  │                     │  │
│  └──────┬──────┘  └──────┬──────┘  └─────────────────────┘  │
└─────────┼────────────────┼───────────────────────────────────┘
│                │
▼                ▼
┌─────────────────────────────────────────────────────────────┐
│                      CDN / Edge (CloudFront)                 │
└─────────────────────────────────────────────────────────────┘
│
▼
┌─────────────────────────────────────────────────────────────┐
│                      Load Balancer (ALB)                     │
└─────────────────────────────────────────────────────────────┘
│
┌─────┴─────┐
▼           ▼
┌─────────┐ ┌─────────┐
│ Frontend│ │ Backend │
│ (ECS)   │ │ (ECS)   │
└────┬────┘ └────┬────┘
│           │
│    ┌──────┴──────┐
│    │             │
▼    ▼             ▼
┌─────────┐    ┌─────────────────┐
│  S3     │    │   Services      │
│ (Assets)│    │ ┌─────────────┐ │
└─────────┘    │ │  RAG Engine │ │
│ │  (PGVector) │ │
│ └─────────────┘ │
│ ┌─────────────┐ │
│ │   Agents    │ │
│ │ (LangGraph) │ │
│ └─────────────┘ │
│ ┌─────────────┐ │
│ │Optimization │ │
│ │  (OR-Tools) │ │
│ └─────────────┘ │
└─────────────────┘
│
┌───────────────┼───────────────┐
▼               ▼               ▼
┌─────────┐    ┌─────────┐    ┌──────────┐
│PostgreSQL│    │  Redis  │    │  MCP     │
│+pgvector │    │ (Cache) │    │ Servers  │
└─────────┘    └─────────┘    └──────────┘

### Frontend (Next.js 14)

- **App Router**: Server-side rendering for optimal performance
- **State Management**: 
  - Zustand for client state
  - TanStack Query for server state
- **Real-time**: WebSocket connection for live updates
- **Maps**: Leaflet with custom routing visualization

### Backend (FastAPI)

- **API Layer**: RESTful + WebSocket endpoints
- **Authentication**: JWT with refresh tokens
- **Rate Limiting**: Redis-based with sliding window
- **Background Tasks**: Celery for async processing

### AI/ML Services

#### RAG Pipeline
1. **Embedding**: OpenAI text-embedding-3-large
2. **Vector Store**: PostgreSQL pgvector
3. **Retrieval**: Hybrid search (vector + BM25)
4. **Re-ranking**: Cohere Rerank API

#### Replanning Agent (LangGraph)
┌─────────┐    ┌─────────────┐    ┌─────────────┐
│  Start  │───▶│Assess Impact│───▶│Find Alternatives│
└─────────┘    └─────────────┘    └─────────────┘
│
┌─────────────────────┘
▼
┌─────────────┐    ┌─────────────┐
│Apply Changes│◀───│   Propose   │
└─────────────┘    └─────────────┘

#### Optimization Engine (OR-Tools)
- **Algorithm**: VRP with Time Windows
- **Objectives**: Multi-objective Pareto optimization
- **Constraints**: Time, budget, preferences, opening hours

### Data Storage

#### PostgreSQL
- **Main Database**: Trip data, users, itineraries
- **Vector Extension**: pgvector for embeddings
- **Partitioning**: By date for large tables

#### Redis
- **Session Store**: User sessions
- **Cache**: MCP responses, frequent queries
- **Rate Limiting**: Request throttling
- **Pub/Sub**: Real-time notifications

## Security Architecture

### Authentication Flow
┌────────┐                                    ┌────────┐
│ Client │─────(1) Login Credentials─────────▶│ Server │
└────────┘                                    └────────┘
│                                               │
│◀────────(2) Access + Refresh Tokens──────────│
│                                               │
│─────(3) API Request with Access Token───────▶│
│                                               │
│◀────────(4) Protected Resource───────────────│
│                                               │
│─────(5) Refresh Token (when expired)────────▶│
│                                               │
│◀────────(6) New Access Token─────────────────│


### Security Measures

1. **Transport**: TLS 1.3 for all communications
2. **Authentication**: JWT with short expiry + refresh tokens
3. **Authorization**: RBAC with fine-grained permissions
4. **Data**: Encryption at rest (AES-256) and in transit
5. **Secrets**: AWS Secrets Manager for all credentials
6. **Network**: VPC isolation, security groups, WAF

## Scalability

### Horizontal Scaling
- **Stateless Backend**: Easy to scale ECS tasks
- **Database**: Read replicas for query scaling
- **Cache**: Redis Cluster mode

### Performance Optimizations
- **Caching**: Multi-layer (CDN, Redis, in-memory)
- **Database**: Connection pooling, query optimization
- **Async Processing**: Background jobs for heavy tasks

## Monitoring & Observability

### Metrics (Prometheus)
- Application: Request rate, latency, errors
- Business: Active trips, optimizations, user engagement
- Infrastructure: CPU, memory, disk, network

### Logging (Structured)
- Format: JSON with correlation IDs
- Levels: DEBUG, INFO, WARN, ERROR
- Shipping: CloudWatch Logs → S3 → Athena

### Tracing (OpenTelemetry)
- Distributed tracing across services
- Performance bottleneck identification