"""Script principal para el IP WHOIS Crawler"""

import sys
import os
import yaml
import argparse
from pathlib import Path

# Agregar el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.whois_client import WhoisClient
from src.geo_client import GeoClient
from src.progress_manager import ProgressManager
from src.ip_processor import IPProcessor
from src.report_generator import ReportGenerator


def load_config(config_path: str = "config/config.yaml") -> dict:
    """Carga la configuración desde el archivo YAML"""
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        print(f"✓ Configuración cargada desde {config_path}")
        return config
    except Exception as e:
        print(f"✗ Error cargando configuración: {e}")
        sys.exit(1)


def load_ips(file_path: str) -> list:
    """Carga las IPs desde un archivo de texto"""
    if not os.path.exists(file_path):
        print(f"✗ Archivo de IPs no encontrado: {file_path}")
        sys.exit(1)
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            # Leer líneas, eliminar espacios y comentarios
            ips = []
            for line in f:
                line = line.strip()
                # Ignorar líneas vacías y comentarios
                if line and not line.startswith('#'):
                    ips.append(line)
        
        print(f"✓ Cargadas {len(ips)} IPs desde {file_path}")
        return ips
    except Exception as e:
        print(f"✗ Error cargando IPs: {e}")
        sys.exit(1)


def setup_logging(config: dict):
    """Configura el sistema de logging"""
    import logging
    from logging.handlers import RotatingFileHandler
    
    log_config = config.get('logging', {})
    log_file = log_config.get('file', 'logs/crawler.log')
    log_level = log_config.get('level', 'INFO')
    max_bytes = log_config.get('max_file_size_mb', 10) * 1024 * 1024
    backup_count = log_config.get('backup_count', 5)
    
    # Crear directorio de logs si no existe
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    # Configurar logging
    logging.basicConfig(
        level=getattr(logging, log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            RotatingFileHandler(
                log_file,
                maxBytes=max_bytes,
                backupCount=backup_count,
                encoding='utf-8'
            ),
            logging.StreamHandler()
        ]
    )
    
    print(f"✓ Logging configurado: {log_file}")


def main():
    """Función principal"""
    
    # Parsear argumentos de línea de comandos
    parser = argparse.ArgumentParser(
        description='IP WHOIS Crawler - Análisis de direcciones IP con WHOIS y geolocalización'
    )
    parser.add_argument(
        '--config',
        default='config/config.yaml',
        help='Ruta al archivo de configuración (default: config/config.yaml)'
    )
    parser.add_argument(
        '--reset',
        action='store_true',
        help='Reiniciar el procesamiento desde cero (ignorar progreso guardado)'
    )
    parser.add_argument(
        '--report-only',
        action='store_true',
        help='Solo generar reportes a partir de datos existentes'
    )
    
    args = parser.parse_args()
    
    # Banner
    print("\n" + "="*70)
    print(" "*20 + "IP WHOIS CRAWLER v1.0")
    print("="*70 + "\n")
    
    # Cargar configuración
    config = load_config(args.config)
    
    # Configurar logging
    setup_logging(config)
    
    # Rutas de archivos
    input_file = config['input']['file']
    output_raw = config['output']['raw_data']
    output_stats = config['output']['statistics']
    progress_file = config['output']['progress_file']
    
    # Crear directorios de salida si no existen
    os.makedirs(os.path.dirname(output_raw), exist_ok=True)
    os.makedirs(os.path.dirname(output_stats), exist_ok=True)
    
    # Modo solo reporte
    if args.report_only:
        print("📊 Modo: Solo generación de reportes\n")
        generator = ReportGenerator()
        generator.load_data(output_raw)
        stats = generator.generate_statistics()
        generator.save_statistics(output_stats, stats)
        generator.print_summary(stats)
        print("\n✓ Reportes generados exitosamente\n")
        return
    
    # Cargar IPs
    all_ips = load_ips(input_file)
    
    if not all_ips:
        print("✗ No se encontraron IPs para procesar")
        sys.exit(1)
    
    # Inicializar componentes
    print("\n" + "─"*70)
    print("Inicializando componentes...")
    print("─"*70 + "\n")
    
    # Progress Manager
    progress_manager = ProgressManager(progress_file)
    
    # Reiniciar si se solicita
    if args.reset:
        print("⚠ Reiniciando progreso desde cero...")
        progress_manager.clear()
        if os.path.exists(output_raw):
            os.remove(output_raw)
    
    # Obtener IPs pendientes
    if config['execution']['resume_on_restart']:
        ips_to_process = progress_manager.get_pending_ips(all_ips)
        if len(ips_to_process) < len(all_ips):
            print(f"✓ Reanudando desde progreso anterior")
            print(f"  Ya procesadas: {len(all_ips) - len(ips_to_process)}")
            print(f"  Por procesar: {len(ips_to_process)}")
    else:
        ips_to_process = all_ips
    
    if not ips_to_process:
        print("\n✓ Todas las IPs ya fueron procesadas")
        print("  Usa --reset para reiniciar o --report-only para regenerar reportes\n")
        # Generar reportes de los datos existentes
        generator = ReportGenerator()
        generator.load_data(output_raw)
        stats = generator.generate_statistics()
        generator.save_statistics(output_stats, stats)
        generator.print_summary(stats)
        return
    
    # WHOIS Client
    whois_config = config.get('whois', {})
    whois_client = WhoisClient(
        timeout=whois_config.get('timeout', 10),
        enabled=whois_config.get('enabled', True)
    )
    
    # Geo Client
    geo_services = config.get('geo_services', [])
    rate_limit = config['rate_limiting']['requests_per_minute']
    geo_client = GeoClient(geo_services, rate_limit)
    
    # IP Processor
    processing_config = config['processing']
    ip_processor = IPProcessor(
        whois_client=whois_client,
        geo_client=geo_client,
        progress_manager=progress_manager,
        max_workers=processing_config.get('max_workers', 5),
        batch_size=processing_config.get('batch_size', 100),
        retry_attempts=processing_config.get('retry_attempts', 3),
        delay_between_requests=config['rate_limiting'].get('delay_between_requests', 1.5)
    )
    
    # Procesar IPs
    try:
        ip_processor.process_ips(
            ips=ips_to_process,
            output_file=output_raw,
            verbose=config['execution'].get('verbose', True)
        )
    except KeyboardInterrupt:
        print("\n\n⚠ Procesamiento interrumpido por el usuario")
        print("  El progreso ha sido guardado. Ejecuta nuevamente para continuar.\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ Error durante el procesamiento: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    # Generar reportes
    print("\n" + "─"*70)
    print("Generando reportes...")
    print("─"*70 + "\n")
    
    generator = ReportGenerator()
    generator.load_data(output_raw)
    stats = generator.generate_statistics()
    generator.save_statistics(output_stats, stats)
    generator.print_summary(stats)
    
    # Limpiar progreso si está configurado
    if config['execution'].get('clear_progress_on_complete', False):
        progress_manager.clear()
        print("✓ Archivo de progreso limpiado")
    
    print("\n" + "="*70)
    print(" "*20 + "PROCESO COMPLETADO")
    print("="*70)
    print(f"\n📁 Archivos generados:")
    print(f"  • Datos brutos: {output_raw}")
    print(f"  • Estadísticas: {output_stats}")
    print(f"\n✓ ¡Análisis completado exitosamente!\n")


if __name__ == '__main__':
    main()

