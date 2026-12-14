@echo off
setlocal
set "profile=--new"
if not "%~1"=="" set "profile=%~f1"
if /i "%~1"=="--new" set "profile=--new"
if /i "%~1"=="--estate" set "profile=--estate"
pushd "%~dp0" || exit /b 1
"runtime\python.exe" -X utf8 -B "app\play.py" "%profile%"
set "result=%errorlevel%"
popd
if not "%result%"=="0" pause
exit /b %result%
