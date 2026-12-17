@echo off
cd /d "%~dp0"
title Lagun - NeuroEcosystem
python lagoon_view.py
if errorlevel 1 pause
