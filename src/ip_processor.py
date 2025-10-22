"""Procesador principal de IPs con consultas paralelas"""

import concurrent.futures
import time
from typing import Dict, List, Optional
from datetime import datetime
import csv
import os

from .whois_client import WhoisClient
from .geo_client import GeoClient
from .progress_manager import ProgressManager


class IPProcessor:
    """Procesador de IPs con consultas paralelas de WHOIS y geolocalización"""
    
    def __init__(
        self,
        whois_client: WhoisClient,
        geo_client: GeoClient,
        progress_manager: ProgressManager,
        max_workers: int = 5,
        batch_size: int = 100,
        retry_attempts: int = 3,
        delay_between_requests: float = 1.5
    ):
        self.whois_client = whois_client
        self.geo_client = geo_client
        self.progress_manager = progress_manager
        self.max_workers = max_workers
        self.batch_size = batch_size
        self.retry_attempts = retry_attempts
        self.delay = delay_between_requests
        
        self.results: List[Dict] = []
        self.errors: List[Dict] = []
        
        print(f"✓ IPProcessor inicializado con {max_workers} workers")
    
    def _process_single_ip(self, ip: str) -> Optional[Dict]:
        """Procesa una única IP obteniendo información WHOIS y geolocalización"""
        
        try:
            # Agregar delay para evitar saturar servicios
            time.sleep(self.delay)
            
            print(f"  → Procesando {ip}...")
            
            # Obtener información de geolocalización
            geo_info = self.geo_client.get_geo_info(ip, self.retry_attempts)
            
            # Obtener información WHOIS
            whois_info = self.whois_client.get_whois_info(ip, self.retry_attempts)
            
            # Combinar resultados
            result = {
                'ip': ip,
                'timestamp': datetime.now().isoformat(),
                'success': True
            }
            
            # Información de geolocalización
            if geo_info:
                result['country'] = geo_info.get('country', 'Unknown')
                result['country_code'] = geo_info.get('country_code', '')
                result['city'] = geo_info.get('city', 'Unknown')
                result['region'] = geo_info.get('region', '')
                result['latitude'] = geo_info.get('lat')
                result['longitude'] = geo_info.get('lon')
                result['timezone'] = geo_info.get('timezone', '')
                result['isp'] = geo_info.get('isp', 'Unknown')
                result['org_geo'] = geo_info.get('org', 'Unknown')
                result['as'] = geo_info.get('as', '')
                result['geo_source'] = geo_info.get('source', '')
            else:
                result['country'] = 'Unknown'
                result['country_code'] = ''
                result['city'] = 'Unknown'
                result['region'] = ''
                result['latitude'] = None
                result['longitude'] = None
                result['timezone'] = ''
                result['isp'] = 'Unknown'
                result['org_geo'] = 'Unknown'
                result['as'] = ''
                result['geo_source'] = 'Failed'
            
            # Información WHOIS
            if whois_info:
                result['organization'] = whois_info.get('organization', 'Unknown')
                result['asn'] = whois_info.get('asn', '')
                result['asn_cidr'] = whois_info.get('asn_cidr', '')
                result['asn_country'] = whois_info.get('asn_country_code', '')
                result['asn_registry'] = whois_info.get('asn_registry', '')
                result['net_name'] = whois_info.get('net_name', '')
                result['net_country'] = whois_info.get('net_country', '')
            else:
                result['organization'] = 'Unknown'
                result['asn'] = ''
                result['asn_cidr'] = ''
                result['asn_country'] = ''
                result['asn_registry'] = ''
                result['net_name'] = ''
                result['net_country'] = ''
            
            # Marcar como procesada
            self.progress_manager.mark_processed(ip)
            
            print(f"  ✓ {ip} - {result['country']} / {result['city']} - {result['organization']}")
            
            return result
            
        except Exception as e:
            error = {
                'ip': ip,
                'timestamp': datetime.now().isoformat(),
                'success': False,
                'error': str(e)
            }
            self.errors.append(error)
            self.progress_manager.mark_failed(ip)
            print(f"  ✗ Error procesando {ip}: {e}")
            return None
    
    def _save_batch_results(self, output_file: str):
        """Guarda un lote de resultados en el archivo CSV"""
        
        if not self.results:
            return
        
        # Crear directorio si no existe
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # Verificar si el archivo ya existe
        file_exists = os.path.exists(output_file)
        
        # Definir las columnas del CSV
        fieldnames = [
            'ip', 'timestamp', 'country', 'country_code', 'city', 'region',
            'latitude', 'longitude', 'timezone', 'isp', 'org_geo', 'as',
            'geo_source', 'organization', 'asn', 'asn_cidr', 'asn_country',
            'asn_registry', 'net_name', 'net_country', 'success'
        ]
        
        try:
            with open(output_file, 'a', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
                
                # Escribir encabezado solo si es un archivo nuevo
                if not file_exists:
                    writer.writeheader()
                
                # Escribir resultados
                for result in self.results:
                    writer.writerow(result)
            
            print(f"  💾 {len(self.results)} resultados guardados en {output_file}")
            
            # Limpiar resultados guardados
            self.results.clear()
            
        except Exception as e:
            print(f"⚠ Error guardando resultados: {e}")
    
    def process_ips(self, ips: List[str], output_file: str, verbose: bool = True):
        """Procesa una lista de IPs en paralelo"""
        
        total_ips = len(ips)
        self.progress_manager.set_total(total_ips)
        
        print(f"\n{'='*60}")
        print(f"Iniciando procesamiento de {total_ips} IPs")
        print(f"Workers: {self.max_workers} | Batch size: {self.batch_size}")
        print(f"{'='*60}\n")
        
        start_time = time.time()
        processed_count = 0
        
        # Usar ThreadPoolExecutor para procesamiento paralelo
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Enviar todas las tareas
            future_to_ip = {executor.submit(self._process_single_ip, ip): ip for ip in ips}
            
            # Procesar resultados a medida que se completan
            for future in concurrent.futures.as_completed(future_to_ip):
                ip = future_to_ip[future]
                processed_count += 1
                
                try:
                    result = future.result()
                    if result:
                        self.results.append(result)
                except Exception as e:
                    print(f"✗ Excepción procesando {ip}: {e}")
                    self.progress_manager.mark_failed(ip)
                
                # Guardar lote y progreso
                if processed_count % self.batch_size == 0:
                    self._save_batch_results(output_file)
                    self.progress_manager.save_progress()
                    
                    # Mostrar estadísticas de progreso
                    elapsed = time.time() - start_time
                    rate = processed_count / elapsed
                    remaining = total_ips - processed_count
                    eta = remaining / rate if rate > 0 else 0
                    
                    stats = self.progress_manager.get_statistics()
                    
                    print(f"\n{'─'*60}")
                    print(f"Progreso: {processed_count}/{total_ips} ({stats['progress_percentage']:.1f}%)")
                    print(f"Tasa: {rate:.2f} IPs/seg | ETA: {eta/60:.1f} min")
                    print(f"Exitosas: {stats['processed'] - stats['failed']} | Fallidas: {stats['failed']}")
                    print(f"{'─'*60}\n")
        
        # Guardar resultados finales
        if self.results:
            self._save_batch_results(output_file)
        
        self.progress_manager.save_progress()
        
        # Resumen final
        elapsed = time.time() - start_time
        stats = self.progress_manager.get_statistics()
        
        print(f"\n{'='*60}")
        print(f"✓ PROCESAMIENTO COMPLETADO")
        print(f"{'='*60}")
        print(f"Total procesadas: {stats['processed']}/{stats['total']}")
        print(f"Exitosas: {stats['processed'] - stats['failed']}")
        print(f"Fallidas: {stats['failed']}")
        print(f"Tasa de éxito: {stats['success_rate']:.1f}%")
        print(f"Tiempo total: {elapsed/60:.1f} minutos")
        print(f"Tasa promedio: {stats['processed']/elapsed:.2f} IPs/seg")
        print(f"{'='*60}\n")
        
        # Guardar errores si hay alguno
        if self.errors:
            self._save_errors(output_file)
    
    def _save_errors(self, output_file: str):
        """Guarda los errores en un archivo separado"""
        error_file = output_file.replace('.csv', '_errors.csv')
        
        try:
            with open(error_file, 'w', newline='', encoding='utf-8') as f:
                fieldnames = ['ip', 'timestamp', 'error']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(self.errors)
            
            print(f"⚠ Errores guardados en {error_file}")
        except Exception as e:
            print(f"⚠ Error guardando archivo de errores: {e}")

