#!/bin/bash
set -e

ENVIRONMENT=${1:-staging}
VERSION=${2:-latest}

echo "🚀 Deploying Voyager to $ENVIRONMENT (version: $VERSION)..."

# Validate environment
if [[ ! "$ENVIRONMENT" =~ ^(staging|production)$ ]]; then
    echo "❌ Invalid environment. Use 'staging' or 'production'"
    exit 1
fi

# AWS Authentication
aws sts get-caller-identity > /dev/null 2>&1 || {
    echo "❌ AWS credentials not configured"
    exit 1
}

# Get ECR login
echo "🔐 Logging into ECR..."
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin ${AWS_ACCOUNT_ID}.dkr.ecr.us-east-1.amazonaws.com

# Build and push images
echo "🏗️  Building images..."
docker build -t voyager-backend:$VERSION ./backend
docker build -t voyager-frontend:$VERSION ./frontend

# Tag and push
echo "📤 Pushing to ECR..."
docker tag voyager-backend:$VERSION ${AWS_ACCOUNT_ID}.dkr.ecr.us-east-1.amazonaws.com/voyager-backend:$VERSION
docker tag voyager-frontend:$VERSION ${AWS_ACCOUNT_ID}.dkr.ecr.us-east-1.amazonaws.com/voyager-frontend:$VERSION

docker push ${AWS_ACCOUNT_ID}.dkr.ecr.us-east-1.amazonaws.com/voyager-backend:$VERSION
docker push ${AWS_ACCOUNT_ID}.dkr.ecr.us-east-1.amazonaws.com/voyager-frontend:$VERSION

# Update ECS service
echo "🔄 Updating ECS service..."
aws ecs update-service \
    --cluster voyager-${ENVIRONMENT} \
    --service voyager-backend-${ENVIRONMENT} \
    --force-new-deployment

echo "✅ Deployment complete!"
echo "⏳ Waiting for service to stabilize..."
aws ecs wait services-stable \
    --cluster voyager-${ENVIRONMENT} \
    --services voyager-backend-${ENVIRONMENT}

echo "🎉 Deployment to $ENVIRONMENT successful!"