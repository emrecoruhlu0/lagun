@echo off
cd /d "%~dp0.."
title Lagun - 3D Okyanus
python -X utf8 -m pelagic.viewer
if errorlevel 1 pause
