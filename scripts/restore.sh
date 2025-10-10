#!/bin/bash
#
# Restore script for MySQL backups
# Usage: ./restore.sh <backup_file.sql.gz>
#

set -e

if [ $# -eq 0 ]; then
    echo "Usage: $0 <backup_file.sql.gz>"
    echo ""
    echo "Available backups:"
    ls -lh /backups/mysql/*.sql.gz 2>/dev/null || echo "  No backups found"
    exit 1
fi

BACKUP_FILE=$1

if [ ! -f "$BACKUP_FILE" ]; then
    echo "❌ Backup file not found: $BACKUP_FILE"
    exit 1
fi

# MySQL configuration
MYSQL_HOST=${DB_HOST:-mysql}
MYSQL_PORT=${DB_PORT:-3306}
MYSQL_USER=${DB_USER:-root}
MYSQL_PASSWORD=${DB_PASSWORD:-nova_senha}
MYSQL_DATABASE=${DB_NAME:-qualitec}

echo "=== Starting restore at $(date) ==="
echo "Backup file: $BACKUP_FILE"
echo "Database: $MYSQL_DATABASE"
echo ""

read -p "⚠️  This will overwrite the database. Are you sure? (yes/no): " CONFIRM

if [ "$CONFIRM" != "yes" ]; then
    echo "Restore cancelled"
    exit 0
fi

echo "Restoring database..."

gunzip < "$BACKUP_FILE" | mysql \
    --host="$MYSQL_HOST" \
    --port="$MYSQL_PORT" \
    --user="$MYSQL_USER" \
    --password="$MYSQL_PASSWORD"

if [ $? -eq 0 ]; then
    echo "✅ Database restored successfully"
else
    echo "❌ Restore failed"
    exit 1
fi

echo "=== Restore completed at $(date) ==="

