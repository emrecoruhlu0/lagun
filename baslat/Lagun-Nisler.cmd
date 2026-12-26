@echo off
cd /d "%~dp0.."
title Lagun - Ekolojik Nisler
python -X utf8 -m reef.viewer --niches
if errorlevel 1 pause
