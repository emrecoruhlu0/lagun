@echo off
cd /d "%~dp0.."
title Lagun - Takimada
python -X utf8 -m reef.viewer --atlas
if errorlevel 1 pause
