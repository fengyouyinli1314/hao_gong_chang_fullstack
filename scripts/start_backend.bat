@echo off
setlocal
cd /d "%~dp0..\backend"
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
