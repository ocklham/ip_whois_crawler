#!/bin/bash
# Script de inicio rápido para Linux/Mac

echo "========================================"
echo "  IP WHOIS Crawler - Inicio Rápido"
echo "========================================"
echo ""

# Verificar si existe el entorno virtual
if [ ! -d "venv" ]; then
    echo "Creando entorno virtual..."
    python3 -m venv venv
    echo ""
fi

# Activar entorno virtual
echo "Activando entorno virtual..."
source venv/bin/activate

# Verificar si están instaladas las dependencias
python -c "import ipwhois" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Instalando dependencias..."
    pip install -r requirements.txt
    echo ""
fi

# Ejecutar el crawler
echo "Iniciando IP WHOIS Crawler..."
echo ""
python src/main.py "$@"

# Desactivar entorno virtual
deactivate

