@echo off
setlocal
call "%~dp0_env.cmd" || exit /b 1
"%SIGHT_HOME%\tools\video-watch\venv\Scripts\python.exe" "%SIGHT_HOME%\skills\video-watch-plus\scripts\asr_hallucination_check.py" %*
exit /b %ERRORLEVEL%
