@echo off
cd /d "%~dp0.."
title Lagun - A F G
python -X utf8 -m dallar.viewer
if errorlevel 1 pause
