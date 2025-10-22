# Estructura del Proyecto 🏗️

## Vista General

```
ip_whois_crawler/
│
├── 📁 config/                       # Configuración
│   └── config.yaml                  # Archivo principal de configuración
│
├── 📁 data/                         # Datos de entrada
│   └── input/
│       └── ips.txt                  # Archivo con IPs a procesar
│
├── 📁 output/                       # Resultados
│   ├── raw/
│   │   └── ip_data.csv              # Datos brutos por IP
│   └── reports/
│       └── statistics.json          # Estadísticas agregadas
│
├── 📁 logs/                         # Logs de ejecución
│   └── crawler.log                  # Log principal
│
├── 📁 src/                          # Código fuente
│   ├── __init__.py                  # Inicialización del paquete
│   ├── main.py                      # Script principal
│   ├── ip_processor.py              # Procesador de IPs con paralelización
│   ├── whois_client.py              # Cliente para consultas WHOIS
│   ├── geo_client.py                # Cliente para geolocalización
│   ├── progress_manager.py          # Gestor de progreso y reanudación
│   └── report_generator.py          # Generador de reportes
│
├── 📄 requirements.txt              # Dependencias de Python
├── 📄 README.md                     # Documentación principal
├── 📄 INSTALL.md                    # Guía de instalación
├── 📄 QUICK_START.md                # Inicio rápido
├── 📄 USAGE_EXAMPLES.md             # Ejemplos de uso
├── 📄 PROJECT_STRUCTURE.md          # Este archivo
├── 📄 .gitignore                    # Archivos ignorados por Git
│
├── 🔧 run.bat                       # Script de inicio para Windows
├── 🔧 run.sh                        # Script de inicio para Linux/Mac
└── 🔧 test_installation.py          # Script de prueba de instalación
```

## Descripción de Componentes

### 📁 Directorios Principales

#### `config/`
Contiene archivos de configuración en formato YAML. Permite personalizar:
- Archivos de entrada/salida
- Número de workers paralelos
- Rate limiting
- Servicios de geolocalización
- Configuración de logging

#### `data/input/`
Archivos de entrada con las IPs a procesar. Formato esperado:
- Una IP por línea
- Comentarios con `#`
- Líneas vacías ignoradas

#### `output/raw/`
Resultados brutos en formato CSV con todos los datos recolectados:
- IP, país, ciudad, región
- Latitud, longitud, timezone
- ISP, organización
- ASN y otros datos de red

#### `output/reports/`
Reportes estadísticos agregados en JSON:
- Distribución por país (%)
- Distribución por ciudad (%)
- Distribución por organización (%)
- Distribución por ISP (%)
- Resumen general

#### `logs/`
Archivos de log con rotación automática:
- Nivel configurable (DEBUG, INFO, WARNING, ERROR)
- Tamaño máximo por archivo
- Backup automático

#### `src/`
Código fuente modular del proyecto.

### 🔧 Módulos Python

#### `main.py`
Script principal que orquesta todo el proceso:
- Carga configuración
- Inicializa componentes
- Gestiona el flujo de ejecución
- Maneja argumentos de línea de comandos
- Genera reportes finales

**Funciones clave:**
- `load_config()`: Carga configuración YAML
- `load_ips()`: Lee archivo de IPs
- `setup_logging()`: Configura sistema de logs
- `main()`: Función principal

#### `ip_processor.py`
Procesador principal con paralelización:
- Gestión de ThreadPoolExecutor
- Procesamiento de lotes
- Guardado incremental
- Manejo de errores
- Estadísticas en tiempo real

**Clase principal:**
- `IPProcessor`: Coordina procesamiento paralelo

**Métodos clave:**
- `process_ips()`: Procesa lista de IPs
- `_process_single_ip()`: Procesa una IP individual
- `_save_batch_results()`: Guarda resultados por lotes

#### `whois_client.py`
Cliente para consultas WHOIS:
- Usa librería ipwhois
- Soporte para RDAP y WHOIS tradicional
- Extracción de organización
- Información de ASN
- Manejo de IPs privadas

**Clase principal:**
- `WhoisClient`: Cliente WHOIS

**Métodos clave:**
- `get_whois_info()`: Consulta WHOIS de una IP
- `_extract_organization()`: Extrae nombre de organización
- `_extract_network_info()`: Extrae info de red

#### `geo_client.py`
Cliente para geolocalización con múltiples proveedores:
- Rotación automática entre servicios
- Rate limiting por servicio
- Soporte para 3 proveedores gratuitos
- Failover automático

**Clases principales:**
- `RateLimiter`: Control de rate limiting
- `GeoClient`: Cliente de geolocalización

**Servicios soportados:**
- ip-api.com
- ipapi.co
- ipinfo.io

#### `progress_manager.py`
Gestor de progreso para reanudación:
- Guarda IPs procesadas
- Permite reanudar tras interrupciones
- Thread-safe
- Estadísticas de progreso

**Clase principal:**
- `ProgressManager`: Gestor de progreso

**Métodos clave:**
- `mark_processed()`: Marca IP como procesada
- `get_pending_ips()`: Obtiene IPs pendientes
- `save_progress()`: Guarda estado actual
- `get_statistics()`: Retorna estadísticas

#### `report_generator.py`
Generador de reportes y estadísticas:
- Carga datos desde CSV
- Calcula distribuciones
- Genera porcentajes
- Exporta a JSON
- Imprime resumen visual

**Clase principal:**
- `ReportGenerator`: Generador de reportes

**Métodos clave:**
- `load_data()`: Carga datos desde CSV
- `generate_statistics()`: Genera estadísticas
- `save_statistics()`: Guarda a JSON
- `print_summary()`: Muestra resumen en consola

### 📄 Archivos de Documentación

#### `README.md`
Documentación principal con:
- Características del proyecto
- Instrucciones de instalación
- Guía de uso básica
- Configuración
- Ejemplos
- Solución de problemas

#### `INSTALL.md`
Guía detallada de instalación para:
- Windows (manual y automática)
- Linux/Mac (manual y automática)
- Verificación de instalación
- Problemas comunes

#### `QUICK_START.md`
Inicio rápido en 5 minutos:
- Instalación express
- Comandos básicos
- Configuración mínima
- Solución rápida de problemas

#### `USAGE_EXAMPLES.md`
Ejemplos detallados para:
- Diferentes escenarios de uso
- Configuraciones específicas
- Integración con otros scripts
- Tips avanzados
- Casos edge

#### `PROJECT_STRUCTURE.md`
Este archivo. Documentación de:
- Estructura del proyecto
- Descripción de componentes
- Propósito de cada módulo

### 🔧 Scripts de Utilidad

#### `run.bat` (Windows)
Script automático que:
- Crea entorno virtual si no existe
- Activa el entorno virtual
- Instala dependencias si faltan
- Ejecuta el crawler
- Desactiva entorno virtual al terminar

#### `run.sh` (Linux/Mac)
Equivalente de `run.bat` para Unix:
- Mismas funcionalidades
- Compatible con bash
- Requiere permisos de ejecución

#### `test_installation.py`
Script de prueba que verifica:
- Instalación de dependencias
- Estructura de carpetas
- Configuración válida
- Módulos importables
- Funcionalidad básica

**Uso:**
```bash
python test_installation.py
```

## Flujo de Ejecución

```
┌─────────────────────────────────────────────┐
│         1. Inicio (main.py)                 │
│   - Cargar configuración                    │
│   - Cargar lista de IPs                     │
│   - Inicializar componentes                 │
└─────────────────┬───────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────┐
│    2. Progress Manager                      │
│   - Verificar IPs ya procesadas             │
│   - Obtener IPs pendientes                  │
└─────────────────┬───────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────┐
│    3. IP Processor (Paralelo)               │
│   - Crear pool de workers                   │
│   - Distribuir IPs entre workers            │
└─────────────────┬───────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────┐
│    4. Por cada IP (en paralelo):            │
│                                             │
│   ┌───────────────────┐                    │
│   │  Geo Client       │                    │
│   │  - Consultar geo  │                    │
│   │  - Rate limiting  │                    │
│   └───────────────────┘                    │
│                                             │
│   ┌───────────────────┐                    │
│   │  WHOIS Client     │                    │
│   │  - Consultar WHOIS│                    │
│   │  - Extraer datos  │                    │
│   └───────────────────┘                    │
│                                             │
│   → Combinar resultados                     │
│   → Guardar en CSV (por lotes)             │
│   → Actualizar progreso                     │
└─────────────────┬───────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────┐
│    5. Report Generator                      │
│   - Cargar datos CSV                        │
│   - Calcular estadísticas                   │
│   - Generar porcentajes                     │
│   - Exportar JSON                           │
│   - Mostrar resumen visual                  │
└─────────────────────────────────────────────┘
```

## Archivos Generados Durante Ejecución

### Temporales
- `output/progress.json` - Estado del procesamiento
- `logs/crawler.log` - Logs de ejecución

### Permanentes
- `output/raw/ip_data.csv` - Datos completos
- `output/raw/ip_data_errors.csv` - Errores (si hay)
- `output/reports/statistics.json` - Estadísticas

## Dependencias

### Principales
- **requests** - HTTP requests
- **PyYAML** - Parsing de configuración
- **ipwhois** - Consultas WHOIS/RDAP

### Estándar Library
- `concurrent.futures` - Paralelización
- `threading` - Thread safety
- `csv` - Manejo de CSV
- `json` - Manejo de JSON
- `logging` - Sistema de logs
- `argparse` - CLI arguments

## Personalización

### Agregar Nuevo Servicio de Geolocalización

1. Editar `src/geo_client.py`
2. Agregar método `_query_nuevo_servicio()`
3. Actualizar `get_geo_info()` con el nuevo servicio
4. Agregar configuración en `config/config.yaml`

### Agregar Nueva Métrica

1. Modificar `src/ip_processor.py` para capturar el dato
2. Actualizar estructura CSV
3. Modificar `src/report_generator.py` para procesarlo
4. Agregar sección en estadísticas

### Cambiar Formato de Salida

1. Editar `src/report_generator.py`
2. Modificar `save_statistics()` para nuevo formato
3. Actualizar documentación

## Consideraciones de Rendimiento

### Memoria
- Procesamiento por lotes evita cargar todo en RAM
- Resultados se escriben incrementalmente

### CPU
- Paralelización limitada por I/O de red
- Workers configurables según hardware

### Red
- Rate limiting evita bloqueos
- Rotación de servicios distribuye carga
- Delays configurables entre requests

### Disco
- Logs con rotación automática
- CSV append mode para eficiencia
- Progress guardado periódicamente

---

**Última actualización:** Octubre 2025
**Versión:** 1.0.0

