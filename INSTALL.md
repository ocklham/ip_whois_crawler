# Guía de Instalación Rápida 🚀

## Para Windows

### Opción 1: Script Automático (Recomendado)

1. Abre el Explorador de Windows y navega a la carpeta del proyecto
2. Haz doble clic en `run.bat`
3. El script automáticamente:
   - Creará el entorno virtual
   - Instalará las dependencias
   - Ejecutará el crawler

### Opción 2: Manual

1. Abre PowerShell o CMD en la carpeta del proyecto:
```cmd
cd C:\ruta\a\ip_whois_crawler
```

2. Crea el entorno virtual:
```cmd
python -m venv venv
```

3. Activa el entorno virtual:
```cmd
venv\Scripts\activate
```

4. Instala las dependencias:
```cmd
pip install -r requirements.txt
```

5. Ejecuta el crawler:
```cmd
python src\main.py
```

## Para Linux/Mac

### Opción 1: Script Automático (Recomendado)

1. Abre la terminal en la carpeta del proyecto
2. Dale permisos de ejecución al script:
```bash
chmod +x run.sh
```

3. Ejecuta el script:
```bash
./run.sh
```

### Opción 2: Manual

1. Abre la terminal en la carpeta del proyecto:
```bash
cd /ruta/a/ip_whois_crawler
```

2. Crea el entorno virtual:
```bash
python3 -m venv venv
```

3. Activa el entorno virtual:
```bash
source venv/bin/activate
```

4. Instala las dependencias:
```bash
pip install -r requirements.txt
```

5. Ejecuta el crawler:
```bash
python src/main.py
```

## Verificación de Instalación

Para verificar que todo está instalado correctamente:

```bash
python -c "import ipwhois, requests, yaml; print('✓ Todas las dependencias instaladas')"
```

## Problemas Comunes

### Error: "python no se reconoce como comando"

**Windows:**
- Asegúrate de tener Python instalado desde [python.org](https://www.python.org/downloads/)
- Durante la instalación, marca la opción "Add Python to PATH"

**Linux/Mac:**
```bash
# Instalar Python 3
sudo apt install python3 python3-pip python3-venv  # Ubuntu/Debian
brew install python3                                # Mac
```

### Error: "pip no se reconoce como comando"

```bash
python -m ensurepip --upgrade
```

### Error: "No module named 'ipwhois'"

```bash
pip install ipwhois
```

### Permisos denegados (Linux/Mac)

```bash
chmod +x run.sh
sudo chown -R $USER:$USER .
```

## Actualización

Para actualizar las dependencias:

```bash
# Activar entorno virtual primero
pip install --upgrade -r requirements.txt
```

## Desinstalación

Para eliminar el entorno virtual:

**Windows:**
```cmd
rmdir /s /q venv
```

**Linux/Mac:**
```bash
rm -rf venv
```

---

¿Necesitas ayuda? Revisa el archivo README.md para más información.

