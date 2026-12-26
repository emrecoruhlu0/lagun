@echo off
cd /d "%~dp0.."
title Lagun - Deney Gecmisi
python -X utf8 -m ufuk.viewer --history
if errorlevel 1 pause
