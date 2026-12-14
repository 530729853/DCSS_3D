@echo off
cd /d "%~dp0stone_soup-console-0.35"
"..\runtime\python.exe" -X utf8 -B "zh_console\front.py"
if errorlevel 1 pause
