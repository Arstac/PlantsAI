@echo off
REM Script to run Celery worker for development on Windows

cd /d "%~dp0\.."

echo Starting Celery worker...

celery -A app.core.celery_app worker --loglevel=info --pool=solo
