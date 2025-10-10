#!/bin/bash
#
# Automated backup script for MySQL and MinIO
# Run via cron: 0 2 * * * /app/scripts/backup.sh
#

set -e

# Configuration
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR=${BACKUP_DIR:-/backups}
RETENTION_DAYS=${RETENTION_DAYS:-30}

# MySQL configuration
MYSQL_HOST=${DB_HOST:-mysql}
MYSQL_PORT=${DB_PORT:-3306}
MYSQL_USER=${DB_USER:-root}
MYSQL_PASSWORD=${DB_PASSWORD:-nova_senha}
MYSQL_DATABASE=${DB_NAME:-qualitec}

# MinIO configuration (optional)
MINIO_ENDPOINT=${MINIO_ENDPOINT:-minio:9000}
MINIO_ACCESS_KEY=${MINIO_ROOT_USER:-minioadmin}
MINIO_SECRET_KEY=${MINIO_ROOT_PASSWORD:-minioadmin}
MINIO_BUCKET=${MINIO_BUCKET:-qualitec}

mkdir -p "$BACKUP_DIR/mysql"
mkdir -p "$BACKUP_DIR/minio"

echo "=== Starting backup at $(date) ==="

# MySQL backup
echo "Backing up MySQL database: $MYSQL_DATABASE"
MYSQL_BACKUP_FILE="$BACKUP_DIR/mysql/${MYSQL_DATABASE}_${TIMESTAMP}.sql.gz"

mysqldump \
    --host="$MYSQL_HOST" \
    --port="$MYSQL_PORT" \
    --user="$MYSQL_USER" \
    --password="$MYSQL_PASSWORD" \
    --single-transaction \
    --routines \
    --triggers \
    --events \
    --databases "$MYSQL_DATABASE" \
    | gzip > "$MYSQL_BACKUP_FILE"

if [ $? -eq 0 ]; then
    echo "✅ MySQL backup successful: $MYSQL_BACKUP_FILE"
    echo "   Size: $(du -h "$MYSQL_BACKUP_FILE" | cut -f1)"
else
    echo "❌ MySQL backup failed"
    exit 1
fi

# MinIO backup (if mc client is available)
if command -v mc &> /dev/null; then
    echo "Backing up MinIO bucket: $MINIO_BUCKET"
    
    # Configure mc client
    mc alias set backup "http://$MINIO_ENDPOINT" "$MINIO_ACCESS_KEY" "$MINIO_SECRET_KEY" --api S3v4
    
    # Mirror bucket to local backup
    MINIO_BACKUP_DIR="$BACKUP_DIR/minio/${MINIO_BUCKET}_${TIMESTAMP}"
    mc mirror --preserve backup/"$MINIO_BUCKET" "$MINIO_BACKUP_DIR"
    
    if [ $? -eq 0 ]; then
        echo "✅ MinIO backup successful: $MINIO_BACKUP_DIR"
        
        # Create tar archive
        tar -czf "${MINIO_BACKUP_DIR}.tar.gz" -C "$BACKUP_DIR/minio" "$(basename "$MINIO_BACKUP_DIR")"
        rm -rf "$MINIO_BACKUP_DIR"
        
        echo "   Archive: ${MINIO_BACKUP_DIR}.tar.gz"
        echo "   Size: $(du -h "${MINIO_BACKUP_DIR}.tar.gz" | cut -f1)"
    else
        echo "⚠️  MinIO backup failed (non-critical)"
    fi
else
    echo "⚠️  mc client not found, skipping MinIO backup"
fi

# Clean up old backups
echo "Cleaning up backups older than $RETENTION_DAYS days"
find "$BACKUP_DIR/mysql" -name "*.sql.gz" -mtime +$RETENTION_DAYS -delete
find "$BACKUP_DIR/minio" -name "*.tar.gz" -mtime +$RETENTION_DAYS -delete

echo "=== Backup completed at $(date) ==="
echo ""
echo "Current backup sizes:"
du -sh "$BACKUP_DIR/mysql" 2>/dev/null || echo "  mysql: empty"
du -sh "$BACKUP_DIR/minio" 2>/dev/null || echo "  minio: empty"

