@echo off
setlocal
call "%~dp0_env.cmd" || exit /b 1
if "%~1"=="" (
  echo Usage: transcribe.cmd "file.mp4" [--model small] [--lang zh^|auto] [--srt] [--json] [--keep^|--keep-source]
  exit /b 2
)
"%SIGHT_HOME%\tools\video-watch\venv\Scripts\python.exe" "%SIGHT_HOME%\tools\video-watch\transcribe.py" %*
exit /b %ERRORLEVEL%
