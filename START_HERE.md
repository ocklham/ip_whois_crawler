# 🚀 EMPIEZA AQUÍ - IP WHOIS Crawler

## ¡Bienvenido!

Este es tu punto de partida para usar el **IP WHOIS Crawler**, una herramienta profesional para analizar miles de direcciones IP con información de WHOIS y geolocalización.

---

## ⚡ Inicio Rápido (3 pasos)

### 1️⃣ Instalar Dependencias

**Windows:**
```cmd
python -m pip install -r requirements.txt
```

**Linux/Mac:**
```bash
pip3 install -r requirements.txt
```

### 2️⃣ Agregar tus IPs

Edita el archivo `data/input/ips.txt` y agrega tus direcciones IP (una por línea):

```
8.8.8.8
1.1.1.1
208.67.222.222
```

### 3️⃣ Ejecutar

**Opción A - Script automático:**
```cmd
run.bat          # Windows
./run.sh         # Linux/Mac
```

**Opción B - Manual:**
```bash
python src/main.py
```

---

## 📊 Resultados

Después de ejecutar, encontrarás:

| Archivo | Descripción |
|---------|-------------|
| `output/raw/ip_data.csv` | 📄 Todos los datos de cada IP |
| `output/reports/statistics.json` | 📈 Estadísticas agregadas |
| Consola | 🖥️ Resumen visual con gráficos |

---

## 🎛️ Configuración Básica

Edita `config/config.yaml` para ajustar:

```yaml
processing:
  max_workers: 5              # Más rápido = más workers
  
rate_limiting:
  delay_between_requests: 1.5 # Más lento = más delay
```

**Recomendaciones:**
- **Conexión rápida:** 8-10 workers, 1.0 delay
- **Conexión normal:** 5 workers, 1.5 delay
- **Conexión lenta:** 3 workers, 2.5 delay

---

## 🎯 Comandos Útiles

```bash
# Ejecutar normalmente (reanuda si fue interrumpido)
python src/main.py

# Reiniciar desde cero
python src/main.py --reset

# Solo regenerar reportes
python src/main.py --report-only

# Usar configuración personalizada
python src/main.py --config mi_config.yaml

# Verificar instalación
python test_installation.py
```

---

## 📚 Documentación

| Archivo | Para qué sirve |
|---------|----------------|
| **[README.md](README.md)** | 📖 Documentación completa |
| **[QUICK_START.md](QUICK_START.md)** | ⚡ Guía de 5 minutos |
| **[INSTALL.md](INSTALL.md)** | 💿 Instalación detallada |
| **[USAGE_EXAMPLES.md](USAGE_EXAMPLES.md)** | 💡 10+ ejemplos de uso |
| **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** | 🔧 Solución de problemas |
| **[PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md)** | 🏗️ Arquitectura del proyecto |

---

## 🔍 ¿Qué hace exactamente?

1. **Lee** tu archivo con IPs
2. **Consulta** servicios de geolocalización (ip-api, ipapi, ipinfo)
3. **Consulta** información WHOIS de cada IP
4. **Obtiene:**
   - País y ciudad
   - ISP y organización
   - Coordenadas GPS
   - ASN y rango de red
5. **Genera:**
   - CSV con todos los datos
   - Estadísticas por país, ciudad, organización
   - Reportes visuales

---

## ⏱️ Tiempos Estimados

| Cantidad de IPs | Tiempo Aproximado |
|-----------------|-------------------|
| 100 IPs | 1-2 minutos |
| 1,000 IPs | 10-20 minutos |
| 10,000 IPs | 60-90 minutos |

*Con configuración default (5 workers)*

---

## ✅ Checklist de Verificación

Antes de ejecutar, verifica:

- [ ] Python 3.7+ instalado: `python --version`
- [ ] Dependencias instaladas: `pip list | grep ipwhois`
- [ ] Archivo `data/input/ips.txt` con tus IPs
- [ ] Conexión a internet activa

**Verificación automática:**
```bash
python test_installation.py
```

---

## 🆘 Ayuda Rápida

### Problema: "ipwhois no encontrado"
```bash
pip install ipwhois
```

### Problema: "Muchas IPs fallando"
Edita `config/config.yaml`:
- Reduce `max_workers` a 3
- Aumenta `delay_between_requests` a 2.5

### Problema: "Muy lento"
Edita `config/config.yaml`:
- Aumenta `max_workers` a 8
- Reduce `delay_between_requests` a 1.0

### Más problemas?
Consulta **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)**

---

## 📈 Ejemplo de Resultados

```
🌍 TOP 10 PAÍSES
  ──────────────────────────────────────────────────
  País                         Count   Porcentaje
  ──────────────────────────────────────────────────
  United States                 4523      45.23% ███████████
  United Kingdom                1234      12.34% ███
  Germany                        987       9.87% ██

🏢 TOP 10 ORGANIZACIONES
  ──────────────────────────────────────────────────
  Organización                 Count   Porcentaje
  ──────────────────────────────────────────────────
  Google LLC                   2341      23.41% ██████
  Amazon.com                   1876      18.76% █████
  Microsoft Corporation        1234      12.34% ███
```

---

## 🎓 Próximos Pasos

1. ✅ **Prueba básica** con 10 IPs
2. ✅ **Verifica resultados** en CSV y JSON
3. ✅ **Ajusta configuración** según necesites
4. ✅ **Procesa lista completa**
5. ✅ **Lee ejemplos** en [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md)

---

## 💡 Tips Pro

1. **Empieza pequeño:** Prueba con 10-20 IPs primero
2. **Monitorea logs:** `tail -f logs/crawler.log`
3. **Usa entorno virtual:** `python -m venv venv`
4. **Guarda backups:** `cp output/raw/ip_data.csv backup.csv`
5. **Interrumpir:** `Ctrl+C` guarda progreso automáticamente

---

## 🤝 Características Principales

| Característica | Estado |
|----------------|--------|
| ✅ Procesamiento paralelo | Soportado |
| ✅ Reanudación automática | Soportado |
| ✅ Rate limiting | Soportado |
| ✅ Múltiples proveedores | 3 servicios |
| ✅ WHOIS + Geo | Ambos |
| ✅ Reportes JSON + CSV | Ambos |
| ✅ Configuración flexible | YAML |

---

## 📞 Recursos

- **Documentación completa:** [README.md](README.md)
- **Ejemplos prácticos:** [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md)
- **Arquitectura:** [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md)
- **Problemas:** [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

---

## 🎉 ¡Estás Listo!

```bash
# ¡A analizar IPs!
python src/main.py
```

**¿Dudas?** Lee [README.md](README.md) o [QUICK_START.md](QUICK_START.md)

---

**Versión:** 1.0.0 | **Licencia:** MIT | **Python:** 3.7+

