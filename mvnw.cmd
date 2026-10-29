@echo off
set DIRNAME=%~dp0
if "%DIRNAME%" == "" set DIRNAME=.
"%DIRNAME%\.maven\apache-maven-3.9.9\bin\mvn.cmd" %*