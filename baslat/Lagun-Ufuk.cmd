@echo off
cd /d "%~dp0.."
title Lagun - Ufuk Denizi
python -X utf8 -m ufuk.viewer
if errorlevel 1 pause
