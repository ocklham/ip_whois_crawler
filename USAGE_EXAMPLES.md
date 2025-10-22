# Ejemplos de Uso 📚

## Casos de Uso Comunes

### 1. Análisis Básico de Lista de IPs

**Escenario:** Tienes una lista de 1000 IPs y quieres analizarlas.

```bash
# 1. Prepara tu archivo de IPs
# Edita data/input/ips.txt y agrega tus IPs (una por línea)

# 2. Ejecuta el análisis
python src/main.py

# El programa mostrará progreso en tiempo real y generará:
# - output/raw/ip_data.csv (datos completos)
# - output/reports/statistics.json (estadísticas)
```

### 2. Análisis con Configuración Personalizada

**Escenario:** Quieres procesar más rápido usando 10 workers.

```bash
# 1. Copia la configuración por defecto
cp config/config.yaml config/mi_config.yaml

# 2. Edita mi_config.yaml y cambia:
processing:
  max_workers: 10  # Aumentar workers

# 3. Ejecuta con tu configuración
python src/main.py --config config/mi_config.yaml
```

### 3. Procesamiento Interrumpido

**Escenario:** El análisis se interrumpió y quieres continuar.

```bash
# Simplemente ejecuta el mismo comando
python src/main.py

# El programa automáticamente:
# - Cargará el progreso guardado
# - Continuará desde la última IP procesada
# - No volverá a procesar IPs ya analizadas
```

Salida esperada:
```
✓ Progreso cargado: 3456/10000 IPs procesadas
✓ Reanudando desde progreso anterior
  Ya procesadas: 3456
  Por procesar: 6544
```

### 4. Reiniciar Análisis Completo

**Escenario:** Quieres volver a analizar todo desde cero.

```bash
python src/main.py --reset
```

Esto:
- Borra el archivo de progreso
- Elimina resultados anteriores
- Comienza el análisis desde la primera IP

### 5. Regenerar Solo Reportes

**Escenario:** Ya procesaste las IPs pero quieres actualizar las estadísticas.

```bash
python src/main.py --report-only
```

Útil cuando:
- Quieres cambiar el formato de reportes
- Agregaste más datos al CSV manualmente
- Solo necesitas recalcular estadísticas

### 6. Análisis de Lista Pequeña (Prueba)

**Escenario:** Quieres probar el programa con pocas IPs.

```bash
# 1. Crea un archivo de prueba
echo "8.8.8.8" > data/input/test_ips.txt
echo "1.1.1.1" >> data/input/test_ips.txt
echo "208.67.222.222" >> data/input/test_ips.txt

# 2. Edita config/config.yaml temporalmente
input:
  file: "data/input/test_ips.txt"

# 3. Ejecuta
python src/main.py
```

### 7. Análisis Lento (Evitar Bloqueos)

**Escenario:** Estás siendo bloqueado por los servicios.

```bash
# Edita config/config.yaml:
processing:
  max_workers: 2  # Reducir workers

rate_limiting:
  requests_per_minute: 30  # Más conservador
  delay_between_requests: 3.0  # Más delay
```

### 8. Análisis Rápido (Conexión Robusta)

**Escenario:** Tienes buena conexión y quieres máxima velocidad.

```bash
# Edita config/config.yaml:
processing:
  max_workers: 10  # Más workers

rate_limiting:
  requests_per_minute: 60
  delay_between_requests: 0.5  # Mínimo delay
```

⚠️ **Advertencia:** Aumentar demasiado puede causar bloqueos temporales.

### 9. Solo Geolocalización (Sin WHOIS)

**Escenario:** WHOIS es lento, solo quieres geolocalización.

```bash
# Edita config/config.yaml:
whois:
  enabled: false  # Desactivar WHOIS
```

### 10. Exportar Resultados Específicos

**Escenario:** Quieres solo IPs de cierto país.

```bash
# Después del análisis, filtra con herramientas estándar:

# En Linux/Mac:
cat output/raw/ip_data.csv | grep "United States" > usa_ips.csv

# En Windows (PowerShell):
Select-String -Path output\raw\ip_data.csv -Pattern "United States" | Out-File usa_ips.csv
```

O con Python:
```python
import pandas as pd

df = pd.read_csv('output/raw/ip_data.csv')
usa_ips = df[df['country'] == 'United States']
usa_ips.to_csv('usa_ips.csv', index=False)
```

## Integración con Otros Scripts

### Script Python Personalizado

```python
import sys
sys.path.append('.')

from src.geo_client import GeoClient
from src.whois_client import WhoisClient

# Configurar clientes
config = {
    'geo_services': [
        {'name': 'ip-api', 'url': 'http://ip-api.com/json/{ip}', 'enabled': True, 'rate_limit': 45}
    ]
}

geo_client = GeoClient(config['geo_services'])
whois_client = WhoisClient()

# Analizar una IP
ip = "8.8.8.8"
geo_info = geo_client.get_geo_info(ip)
whois_info = whois_client.get_whois_info(ip)

print(f"IP: {ip}")
print(f"País: {geo_info['country']}")
print(f"Organización: {whois_info['organization']}")
```

### Automatización con Cron (Linux)

```bash
# Analizar IPs diariamente a las 2 AM
crontab -e

# Agregar:
0 2 * * * cd /ruta/a/ip_whois_crawler && ./run.sh
```

### Automatización con Task Scheduler (Windows)

1. Abre "Programador de tareas"
2. Crear tarea básica
3. Trigger: Diariamente a las 2:00 AM
4. Acción: Ejecutar `run.bat` en la carpeta del proyecto

## Análisis de Grandes Volúmenes

### 10,000+ IPs

```yaml
# Configuración recomendada:
processing:
  max_workers: 8
  batch_size: 500  # Guardar más frecuentemente
  retry_attempts: 2  # Menos reintentos

rate_limiting:
  requests_per_minute: 45
  delay_between_requests: 1.5
```

**Tiempo estimado:** 60-90 minutos

### 50,000+ IPs

Divide el archivo de entrada:

```bash
# Dividir en archivos de 10,000 IPs
split -l 10000 todas_las_ips.txt ips_parte_

# Procesar cada parte
for file in ips_parte_*; do
    # Editar config para usar $file
    python src/main.py
    # Esperar entre lotes
    sleep 3600  # 1 hora
done

# Combinar resultados
cat output/raw/ip_data_*.csv > todas_las_ips_analizadas.csv
```

## Solución de Problemas por Escenario

### Escenario: Muchas IPs fallidas

```bash
# 1. Revisar el archivo de errores
cat output/raw/ip_data_errors.csv

# 2. Si es por rate limiting:
# - Reducir max_workers
# - Aumentar delay_between_requests
# - Deshabilitar servicios problemáticos

# 3. Re-intentar solo las fallidas
python src/main.py --reset
```

### Escenario: Resultados incompletos

```bash
# Verificar configuración de servicios
cat config/config.yaml | grep -A 10 "geo_services"

# Asegurarse de que al menos un servicio esté habilitado
```

### Escenario: Progreso bloqueado

```bash
# Si el progreso parece congelado:
# 1. Ctrl+C para detener
# 2. Verificar logs
cat logs/crawler.log | tail -n 50

# 3. Reanudar
python src/main.py
```

## Tips Avanzados

### 1. Usar con API Tokens

Si tienes tokens de API para servicios premium:

```yaml
geo_services:
  - name: "ipinfo"
    url: "https://ipinfo.io/{ip}/json"
    enabled: true
    rate_limit: 1000  # Límite mayor con token
    token: "tu_token_aqui"
```

### 2. Análisis Paralelo de Múltiples Archivos

```bash
# Lanzar múltiples instancias con diferentes configs
python src/main.py --config config1.yaml &
python src/main.py --config config2.yaml &
python src/main.py --config config3.yaml &
```

Asegúrate de que cada config use archivos de salida diferentes.

### 3. Monitoreo en Tiempo Real

```bash
# Terminal 1: Ejecutar crawler
python src/main.py

# Terminal 2: Monitorear progreso
watch -n 5 "cat output/progress.json | python -m json.tool"

# Terminal 3: Ver logs en tiempo real
tail -f logs/crawler.log
```

---

¿Necesitas un caso de uso específico no cubierto aquí? Consulta el README.md o adapta estos ejemplos a tu necesidad.

