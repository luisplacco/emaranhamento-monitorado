@echo off
setlocal
cd /d "%~dp0"
node web\build.mjs
if errorlevel 1 (
    echo Instale Node.js 22 ou superior para construir a pagina local.
    pause
    exit /b 1
)
start "" "%~dp0dist\emaranhamento.html"
