#!/bin/bash
set -e

echo "🚀 Setting up Voyager development environment..."

# Check prerequisites
command -v docker >/dev/null 2>&1 || { echo "❌ Docker is required but not installed. Aborting." >&2; exit 1; }
command -v docker-compose >/dev/null 2>&1 || { echo "❌ Docker Compose is required but not installed. Aborting." >&2; exit 1; }

# Create environment files
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your API keys before starting"
fi

if [ ! -f backend/.env ]; then
    cp backend/.env.example backend/.env
fi

# Create necessary directories
mkdir -p postgres_data redis_data certbot/conf certbot/www

# Build and start services
echo "🏗️  Building Docker images..."
docker-compose build

echo "📦 Installing frontend dependencies..."
docker-compose run --rm frontend npm install

echo "🗄️  Running database migrations..."
docker-compose up -d postgres redis
sleep 5
docker-compose run --rm backend alembic upgrade head

echo "✅ Setup complete! Run 'docker-compose up' to start the application"