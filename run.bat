@echo off
REM Script de inicio rápido para Windows

echo ========================================
echo   IP WHOIS Crawler - Inicio Rápido
echo ========================================
echo.

REM Verificar si existe el entorno virtual
if not exist "venv\" (
    echo Creando entorno virtual...
    python -m venv venv
    echo.
)

REM Activar entorno virtual
echo Activando entorno virtual...
call venv\Scripts\activate.bat

REM Verificar si están instaladas las dependencias
python -c "import ipwhois" 2>nul
if errorlevel 1 (
    echo Instalando dependencias...
    pip install -r requirements.txt
    echo.
)

REM Ejecutar el crawler
echo Iniciando IP WHOIS Crawler...
echo.
python src\main.py %*

REM Desactivar entorno virtual
deactivate

