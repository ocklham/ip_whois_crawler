# Guía de Solución de Problemas 🔧

## Problemas Comunes y Soluciones

### 1. Errores de Instalación

#### Error: "python no se reconoce como comando"

**Problema:** Python no está instalado o no está en el PATH.

**Solución Windows:**
```cmd
1. Descargar Python desde python.org
2. Durante instalación, marcar "Add Python to PATH"
3. Reiniciar terminal
4. Verificar: python --version
```

**Solución Linux:**
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

**Solución Mac:**
```bash
brew install python3
```

#### Error: "No module named 'ipwhois'"

**Problema:** Dependencias no instaladas.

**Solución:**
```bash
pip install -r requirements.txt
```

Si persiste:
```bash
pip install ipwhois requests PyYAML --upgrade
```

#### Error: "pip no se reconoce como comando"

**Problema:** pip no está instalado o configurado.

**Solución:**
```bash
python -m ensurepip --upgrade
python -m pip install --upgrade pip
```

### 2. Errores de Ejecución

#### Error: "FileNotFoundError: config/config.yaml"

**Problema:** Estructura de carpetas incompleta.

**Solución:**
```bash
# Verificar que estás en la carpeta correcta
pwd  # Linux/Mac
cd   # Windows

# Debe mostrar: .../ip_whois_crawler

# Si no, navega a la carpeta correcta
cd ruta/a/ip_whois_crawler

# Verificar que existe el archivo
ls config/config.yaml  # Linux/Mac
dir config\config.yaml # Windows
```

#### Error: "FileNotFoundError: data/input/ips.txt"

**Problema:** Archivo de IPs no existe.

**Solución:**
```bash
# Crear el archivo
touch data/input/ips.txt  # Linux/Mac
type nul > data\input\ips.txt  # Windows

# Agregar IPs
echo "8.8.8.8" >> data/input/ips.txt
echo "1.1.1.1" >> data/input/ips.txt
```

#### Error: "No se encontraron IPs para procesar"

**Problema:** El archivo de IPs está vacío o solo tiene comentarios.

**Solución:**
1. Abre `data/input/ips.txt`
2. Verifica que haya IPs válidas
3. Las líneas con `#` son ignoradas
4. Debe haber al menos una IP sin `#`

**Formato correcto:**
```
# Comentario (ignorado)
8.8.8.8
1.1.1.1
```

### 3. Problemas de Red y Rate Limiting

#### Muchas IPs fallando con errores de timeout

**Problema:** Problemas de conexión o rate limiting muy agresivo.

**Solución 1 - Reducir velocidad:**

Edita `config/config.yaml`:
```yaml
processing:
  max_workers: 3  # Reducir de 5 a 3

rate_limiting:
  delay_between_requests: 2.5  # Aumentar delay
```

**Solución 2 - Verificar conexión:**
```bash
# Probar conectividad
ping 8.8.8.8
curl http://ip-api.com/json/8.8.8.8
```

#### Error: "429 Too Many Requests"

**Problema:** Excediendo límites de API gratuita.

**Solución:**

Edita `config/config.yaml`:
```yaml
processing:
  max_workers: 2  # Reducir workers

rate_limiting:
  requests_per_minute: 30  # Reducir rate
  delay_between_requests: 3.0  # Aumentar delay

# Deshabilitar algún servicio temporalmente
geo_services:
  - name: "ip-api"
    enabled: false  # Deshabilitar temporalmente
```

Espera 1 hora antes de reintentar.

#### Error: "Connection refused" o "Network unreachable"

**Problema:** Firewall, proxy o VPN bloqueando conexiones.

**Solución:**
1. Verificar firewall:
   - Windows: Permitir Python en firewall
   - Linux: `sudo ufw allow out 80/tcp` y `sudo ufw allow out 443/tcp`

2. Si usas proxy, configura:
```bash
# Linux/Mac
export HTTP_PROXY="http://proxy:puerto"
export HTTPS_PROXY="http://proxy:puerto"

# Windows (PowerShell)
$env:HTTP_PROXY="http://proxy:puerto"
$env:HTTPS_PROXY="http://proxy:puerto"
```

3. Si usas VPN, intenta desactivarla temporalmente

### 4. Problemas con WHOIS

#### Error: "ipwhois lookup failed" para todas las IPs

**Problema:** Servidor WHOIS bloqueado o librería con problemas.

**Solución temporal - Deshabilitar WHOIS:**

Edita `config/config.yaml`:
```yaml
whois:
  enabled: false  # Deshabilitar WHOIS temporalmente
```

Solo obtendrás geolocalización, pero el programa funcionará.

**Solución permanente:**
```bash
# Reinstalar ipwhois
pip uninstall ipwhois
pip install ipwhois --upgrade

# O usar versión alternativa
pip install python-whois
```

#### IPs privadas no se procesan correctamente

**Problema:** IPs privadas (192.168.x.x, 10.x.x.x) no necesitan consultas externas.

**Comportamiento esperado:** El programa detecta IPs privadas automáticamente y las marca como "Private IP" sin hacer consultas externas.

**Solución:** Ninguna acción necesaria, es comportamiento normal.

### 5. Problemas de Rendimiento

#### El programa es muy lento

**Problema:** Configuración muy conservadora.

**Solución - Acelerar (con precaución):**

Edita `config/config.yaml`:
```yaml
processing:
  max_workers: 8  # Aumentar workers

rate_limiting:
  delay_between_requests: 1.0  # Reducir delay
```

⚠️ **Advertencia:** Aumentar demasiado puede causar bloqueos.

#### El programa consume mucha memoria

**Problema:** Batch size muy grande.

**Solución:**

Edita `config/config.yaml`:
```yaml
processing:
  batch_size: 50  # Reducir de 100 a 50
```

#### El progreso se queda congelado

**Posibles causas:**
1. Worker atascado en timeout
2. Servicio de API caído
3. Problema de red

**Solución:**
1. Presiona `Ctrl+C` para detener
2. Verifica logs: `cat logs/crawler.log | tail -n 50`
3. Identifica el problema en los logs
4. Ajusta configuración según el error
5. Reinicia: `python src/main.py`

El progreso se guardó automáticamente.

### 6. Problemas con Resultados

#### El archivo CSV está vacío o incompleto

**Problema:** El programa se detuvo antes de guardar.

**Solución:**
```bash
# Verificar si hay progreso guardado
cat output/progress.json

# Si hay progreso, simplemente reanudar
python src/main.py

# Los resultados se irán agregando al CSV
```

#### Estadísticas muestran 0 en todo

**Problema:** No hay datos exitosos en el CSV.

**Solución:**
1. Verificar el CSV: `head output/raw/ip_data.csv`
2. Verificar columna "success"
3. Si todas son "False", revisar errores en logs
4. Ajustar configuración según errores encontrados
5. Usar `--reset` para reiniciar

#### Error: "KeyError" al generar reportes

**Problema:** Formato de CSV incompatible.

**Solución:**
```bash
# Regenerar CSV desde cero
python src/main.py --reset

# O si solo quieres regenerar reportes
python src/main.py --report-only
```

### 7. Problemas de Progreso y Reanudación

#### El programa no reanuda desde donde se quedó

**Problema:** Archivo de progreso corrupto o configuración incorrecta.

**Solución:**
```bash
# Verificar archivo de progreso
cat output/progress.json

# Si está corrupto, borrarlo
rm output/progress.json  # Linux/Mac
del output\progress.json  # Windows

# Verificar configuración
grep "resume_on_restart" config/config.yaml
# Debe ser: true
```

#### Quiero reiniciar desde cero pero tiene progreso guardado

**Solución:**
```bash
# Opción 1: Usar flag --reset
python src/main.py --reset

# Opción 2: Borrar archivos manualmente
rm output/progress.json
rm output/raw/ip_data.csv
rm output/reports/statistics.json
```

### 8. Errores de Permisos

#### Error: "Permission denied" al escribir archivos

**Problema:** Sin permisos de escritura.

**Solución Linux/Mac:**
```bash
# Dar permisos al directorio
chmod -R 755 output/
chmod -R 755 logs/

# O cambiar propietario
sudo chown -R $USER:$USER .
```

**Solución Windows:**
1. Clic derecho en carpeta "output"
2. Propiedades → Seguridad
3. Editar → Agregar permisos de escritura

#### Error: "Permission denied" al ejecutar run.sh

**Problema:** Script sin permisos de ejecución.

**Solución Linux/Mac:**
```bash
chmod +x run.sh
./run.sh
```

### 9. Problemas con Entorno Virtual

#### Error: "venv activation failed"

**Problema:** Entorno virtual corrupto.

**Solución:**
```bash
# Borrar entorno virtual
rm -rf venv  # Linux/Mac
rmdir /s venv  # Windows

# Recrear
python -m venv venv

# Activar
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate  # Windows

# Reinstalar dependencias
pip install -r requirements.txt
```

#### Librerías instaladas pero no se encuentran

**Problema:** Entorno virtual no activado o instalación en lugar incorrecto.

**Solución:**
```bash
# Verificar que el entorno virtual esté activado
# Deberías ver (venv) al inicio de la línea de comandos

# Si no está activado:
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate  # Windows

# Verificar dónde están instaladas las librerías
pip show ipwhois

# Reinstalar en el entorno correcto
pip install -r requirements.txt
```

### 10. Problemas Específicos de Sistema Operativo

#### Windows: Error "python no es reconocido"

```cmd
# Agregar Python al PATH manualmente
setx PATH "%PATH%;C:\Python39;C:\Python39\Scripts"
```

#### Linux: Error "externally-managed-environment"

```bash
# Usar entorno virtual (recomendado)
python3 -m venv venv
source venv/bin/activate

# O forzar instalación global (no recomendado)
pip install --break-system-packages -r requirements.txt
```

#### Mac: Error con certificados SSL

```bash
# Instalar certificados
/Applications/Python\ 3.x/Install\ Certificates.command
```

## Diagnóstico General

### Script de Diagnóstico

Ejecuta el script de prueba:
```bash
python test_installation.py
```

Este script verifica:
- ✓ Dependencias instaladas
- ✓ Estructura de carpetas
- ✓ Configuración válida
- ✓ Módulos importables
- ✓ Funcionalidad básica

### Revisar Logs

Los logs contienen información detallada:
```bash
# Ver últimos errores
tail -n 100 logs/crawler.log | grep ERROR

# Ver todas las advertencias
grep WARNING logs/crawler.log

# Ver progreso reciente
tail -f logs/crawler.log
```

### Verificar Configuración

```bash
# Validar sintaxis YAML
python -c "import yaml; yaml.safe_load(open('config/config.yaml'))"

# Ver configuración actual
cat config/config.yaml
```

## Obtener Ayuda

### Información del Sistema

Cuando reportes un problema, incluye:

```bash
# Versión de Python
python --version

# Versiones de librerías
pip list

# Sistema operativo
# Windows:
systeminfo | findstr /B /C:"OS"

# Linux/Mac:
uname -a
```

### Logs Relevantes

Adjunta:
- Últimas 50 líneas de `logs/crawler.log`
- Archivo `output/progress.json` (si existe)
- Mensaje de error completo

### Comando Ejecutado

Especifica exactamente qué comando usaste:
```bash
python src/main.py --config mi_config.yaml --reset
```

## Prevención de Problemas

### Checklist Antes de Ejecutar

- [ ] Python 3.7+ instalado
- [ ] Dependencias instaladas: `pip list | grep ipwhois`
- [ ] Archivo de IPs existe y tiene contenido
- [ ] Configuración válida: `python test_installation.py`
- [ ] Espacio en disco suficiente: `df -h` (Linux/Mac)
- [ ] Conexión a internet estable

### Mejores Prácticas

1. **Usa entorno virtual**
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

2. **Empieza con lista pequeña**
   - Prueba con 10-20 IPs primero
   - Verifica que todo funcione
   - Luego procesa lista completa

3. **Guarda backups**
   ```bash
   cp output/raw/ip_data.csv output/raw/ip_data_backup.csv
   ```

4. **Monitorea el proceso**
   ```bash
   # En otra terminal
   tail -f logs/crawler.log
   ```

5. **Ajusta configuración gradualmente**
   - No cambies muchos parámetros a la vez
   - Prueba cada cambio

---

**¿Problema no resuelto?** Revisa los ejemplos en [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md) o la documentación en [README.md](README.md).

