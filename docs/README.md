# Voyager Documentation

Welcome to the Voyager documentation - your comprehensive guide to the Hyper-Personalized Trip Planner.

## Table of Contents

- [Architecture Overview](architecture/system-architecture.md)
- [Getting Started](development/setup.md)
- [API Documentation](api/README.md)
- [Deployment Guide](deployment/aws-deployment.md)
- [Contributing Guidelines](development/contributing.md)

## Quick Links

- [Frontend Documentation](../frontend/README.md)
- [Backend Documentation](../backend/README.md)
- [Infrastructure](../infrastructure/README.md)

## Project Overview

Voyager is an AI-powered trip planning platform that creates dynamic, personalized itineraries with real-time adaptation capabilities.

### Key Features

- 🤖 **AI-Powered Planning**: RAG-based destination insights and recommendations
- ⚡ **Real-Time Adaptation**: Automatic replanning based on weather, delays, and disruptions
- 🎯 **Multi-Objective Optimization**: Pareto-optimal solutions balancing cost, experience, and time
- 🗺️ **Interactive Maps**: Visual itinerary planning with route optimization
- 📱 **Real-Time Updates**: WebSocket-based live updates during trips

## Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.11)
- **Database**: PostgreSQL 15 + pgvector
- **Cache**: Redis 7
- **AI/ML**: LangChain, OpenAI, LangGraph, OR-Tools
- **MCP**: Google Maps, Booking.com, Weather APIs

### Frontend
- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS + shadcn/ui
- **State**: Zustand + TanStack Query
- **Maps**: Leaflet

### Infrastructure
- **Cloud**: AWS (ECS, RDS, ElastiCache, ALB)
- **IaC**: Terraform
- **CI/CD**: GitHub Actions
- **Monitoring**: Prometheus + Grafana

## Getting Help

- 🐛 [Report a Bug](../../issues)
- 💡 [Request a Feature](../../issues)
- 💬 [Discussions](../../discussions)

## License

[MIT License](../LICENSE)