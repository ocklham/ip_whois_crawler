"""Cliente para servicios de geolocalización de IPs"""

import requests
import time
from typing import Dict, Optional, List
from collections import deque
from datetime import datetime, timedelta
import threading


class RateLimiter:
    """Control de rate limiting para evitar bloqueos"""
    
    def __init__(self, max_requests_per_minute: int):
        self.max_requests = max_requests_per_minute
        self.requests = deque()
        self.lock = threading.Lock()
    
    def wait_if_needed(self):
        """Espera si se ha excedido el límite de peticiones"""
        with self.lock:
            now = datetime.now()
            # Eliminar peticiones de hace más de 1 minuto
            while self.requests and self.requests[0] < now - timedelta(minutes=1):
                self.requests.popleft()
            
            # Si hemos alcanzado el límite, esperar
            if len(self.requests) >= self.max_requests:
                sleep_time = 60 - (now - self.requests[0]).total_seconds()
                if sleep_time > 0:
                    time.sleep(sleep_time + 1)
                    self.requests.clear()
            
            self.requests.append(now)


class GeoClient:
    """Cliente para consultas de geolocalización con múltiples proveedores"""
    
    def __init__(self, services_config: List[Dict], default_rate_limit: int = 30):
        self.services = [s for s in services_config if s.get('enabled', True)]
        self.current_service_index = 0
        self.rate_limiters = {}
        
        # Crear rate limiters para cada servicio
        for service in self.services:
            name = service['name']
            rate_limit = service.get('rate_limit', default_rate_limit)
            self.rate_limiters[name] = RateLimiter(rate_limit)
        
        print(f"✓ GeoClient inicializado con {len(self.services)} servicios")
    
    def _get_next_service(self) -> Dict:
        """Obtiene el siguiente servicio en rotación"""
        if not self.services:
            raise Exception("No hay servicios de geolocalización configurados")
        
        service = self.services[self.current_service_index]
        self.current_service_index = (self.current_service_index + 1) % len(self.services)
        return service
    
    def _query_ip_api(self, ip: str, url: str) -> Optional[Dict]:
        """Consulta ip-api.com"""
        try:
            response = requests.get(url.format(ip=ip), timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') == 'fail':
                return None
            
            return {
                'country': data.get('country', 'Unknown'),
                'country_code': data.get('countryCode', ''),
                'city': data.get('city', 'Unknown'),
                'region': data.get('regionName', ''),
                'isp': data.get('isp', 'Unknown'),
                'org': data.get('org', 'Unknown'),
                'lat': data.get('lat'),
                'lon': data.get('lon'),
                'timezone': data.get('timezone', ''),
                'as': data.get('as', ''),
                'source': 'ip-api'
            }
        except Exception as e:
            print(f"⚠ Error consultando ip-api para {ip}: {e}")
            return None
    
    def _query_ipapi(self, ip: str, url: str) -> Optional[Dict]:
        """Consulta ipapi.co"""
        try:
            response = requests.get(url.format(ip=ip), timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if 'error' in data:
                return None
            
            return {
                'country': data.get('country_name', 'Unknown'),
                'country_code': data.get('country_code', ''),
                'city': data.get('city', 'Unknown'),
                'region': data.get('region', ''),
                'isp': data.get('org', 'Unknown'),
                'org': data.get('org', 'Unknown'),
                'lat': data.get('latitude'),
                'lon': data.get('longitude'),
                'timezone': data.get('timezone', ''),
                'as': data.get('asn', ''),
                'source': 'ipapi'
            }
        except Exception as e:
            print(f"⚠ Error consultando ipapi para {ip}: {e}")
            return None
    
    def _query_ipinfo(self, ip: str, url: str, token: str = "") -> Optional[Dict]:
        """Consulta ipinfo.io"""
        try:
            headers = {}
            if token:
                headers['Authorization'] = f'Bearer {token}'
            
            response = requests.get(url.format(ip=ip), headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if 'error' in data or 'bogon' in data:
                return None
            
            # ipinfo.io tiene un formato diferente
            loc = data.get('loc', ',').split(',')
            
            return {
                'country': data.get('country', 'Unknown'),
                'country_code': data.get('country', ''),
                'city': data.get('city', 'Unknown'),
                'region': data.get('region', ''),
                'isp': data.get('org', 'Unknown'),
                'org': data.get('org', 'Unknown'),
                'lat': float(loc[0]) if len(loc) > 0 and loc[0] else None,
                'lon': float(loc[1]) if len(loc) > 1 and loc[1] else None,
                'timezone': data.get('timezone', ''),
                'as': data.get('org', ''),
                'source': 'ipinfo'
            }
        except Exception as e:
            print(f"⚠ Error consultando ipinfo para {ip}: {e}")
            return None
    
    def get_geo_info(self, ip: str, retry_attempts: int = 3) -> Optional[Dict]:
        """Obtiene información de geolocalización de una IP"""
        
        attempts = 0
        last_error = None
        
        while attempts < retry_attempts:
            try:
                service = self._get_next_service()
                name = service['name']
                url = service['url']
                
                # Aplicar rate limiting
                self.rate_limiters[name].wait_if_needed()
                
                # Consultar según el servicio
                if name == 'ip-api':
                    result = self._query_ip_api(ip, url)
                elif name == 'ipapi':
                    result = self._query_ipapi(ip, url)
                elif name == 'ipinfo':
                    token = service.get('token', '')
                    result = self._query_ipinfo(ip, url, token)
                else:
                    result = None
                
                if result:
                    return result
                
                # Si no hay resultado, intentar con el siguiente servicio
                attempts += 1
                
            except Exception as e:
                last_error = e
                attempts += 1
                if attempts < retry_attempts:
                    time.sleep(2)
        
        print(f"✗ No se pudo obtener geolocalización para {ip} después de {retry_attempts} intentos")
        return None

