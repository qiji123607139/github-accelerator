@echo off
cd /d "%~dp0"
powershell -Command "Start-Process -FilePath 'python' -ArgumentList 'github_accelerator.py' -Verb RunAs"