@echo off
cd /d "%~dp0.."
title Lagun - Ufuk Denizi - F2 CUDA
python -X utf8 -m ufuk.viewer --cuda
if errorlevel 1 pause
