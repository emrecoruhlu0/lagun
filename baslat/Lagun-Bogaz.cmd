@echo off
cd /d "%~dp0.."
title Lagun - Bogaz
python -X utf8 -m reef.viewer
if errorlevel 1 pause
