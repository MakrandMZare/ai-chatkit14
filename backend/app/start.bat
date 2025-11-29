@echo off
cd /d %~dp0
set PYTHONPATH=%PYTHONPATH%;%cd%
call .venv\Scripts\activate
python app\run_server.py
