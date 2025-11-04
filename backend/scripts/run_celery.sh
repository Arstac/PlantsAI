#!/bin/bash
# Script to run Celery worker for development

cd "$(dirname "$0")/.."

echo "🚀 Starting Celery worker..."

celery -A app.core.celery_app worker --loglevel=info --concurrency=2
