@echo off
cd /d "%~dp0.."
title Lagun - Dar Gecit
python -X utf8 -m reef.viewer --channel
if errorlevel 1 pause
