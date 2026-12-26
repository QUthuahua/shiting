@echo off
setlocal
call "%~dp0_env.cmd" || exit /b 1
rem Anonymous public-video fetcher: no credential, no user AppData.
set "BILI_CLI_HOME=%SIGHT_HOME%\state\bili-cli"
set "PYTHONIOENCODING=utf-8"
"%SIGHT_HOME%\tools\bili-cli\venv314\Scripts\python.exe" "%SIGHT_HOME%\bin\fetch_bili_video.py" %*
exit /b %ERRORLEVEL%
