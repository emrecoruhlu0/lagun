@echo off
cd /d "%~dp0.."
title Lagun - Serbest beslenme
python cekirdek\lagoon_view.py --tide
if errorlevel 1 pause
