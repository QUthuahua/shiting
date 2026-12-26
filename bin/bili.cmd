@echo off
setlocal
call "%~dp0_env.cmd" || exit /b 1
rem Keep all bili-cli state inside this package. No user AppData is read or written.
set "BILI_CLI_HOME=%SIGHT_HOME%\state\bili-cli"
if not exist "%BILI_CLI_HOME%" mkdir "%BILI_CLI_HOME%" >nul 2>nul
"%SIGHT_HOME%\tools\bili-cli\venv314\Scripts\python.exe" -c "from bili_cli.main import main; main()" %*
exit /b %ERRORLEVEL%
