@echo off
rem Compatibility entry: forward to the package-level launcher.
call "%~dp0..\..\bin\transcribe.cmd" %*
exit /b %ERRORLEVEL%
