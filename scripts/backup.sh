#!/bin/bash
set -e

BACKUP_DIR="/backups/voyager"
DATE=$(date +%Y%m%d_%H%M%S)
S3_BUCKET="voyager-backups-prod"

echo "💾 Starting backup at $DATE..."

# Database backup
echo "🗄️  Backing up database..."
pg_dump $DATABASE_URL | gzip > $BACKUP_DIR/db_$DATE.sql.gz

# Redis backup
echo "📦 Backing up Redis..."
docker exec voyager-redis redis-cli BGSAVE
docker cp voyager-redis:/data/dump.rdb $BACKUP_DIR/redis_$DATE.rdb

# Upload to S3
echo "☁️  Uploading to S3..."
aws s3 sync $BACKUP_DIR s3://$S3_BUCKET/backups/ --delete

# Cleanup old backups (keep 30 days)
echo "🧹 Cleaning up old backups..."
find $BACKUP_DIR -type f -mtime +30 -delete

echo "✅ Backup complete!"