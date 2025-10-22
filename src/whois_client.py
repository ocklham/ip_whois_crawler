"""Cliente para consultas WHOIS de IPs"""

import ipaddress
from typing import Dict, Optional
import time
import re


class WhoisClient:
    """Cliente para consultas WHOIS usando ipwhois"""
    
    def __init__(self, timeout: int = 10, enabled: bool = True):
        self.timeout = timeout
        self.enabled = enabled
        
        # Intentar importar ipwhois
        try:
            from ipwhois import IPWhois
            self.IPWhois = IPWhois
            self.available = True
            print("✓ WhoisClient inicializado")
        except ImportError:
            print("⚠ Librería 'ipwhois' no disponible. Instala con: pip install ipwhois")
            self.available = False
    
    def _is_valid_ip(self, ip: str) -> bool:
        """Verifica si es una IP válida"""
        try:
            ipaddress.ip_address(ip)
            return True
        except ValueError:
            return False
    
    def _is_private_ip(self, ip: str) -> bool:
        """Verifica si es una IP privada"""
        try:
            return ipaddress.ip_address(ip).is_private
        except ValueError:
            return False
    
    def _extract_organization(self, whois_data: Dict) -> str:
        """Extrae el nombre de la organización de los datos WHOIS"""
        try:
            # Intentar diferentes campos donde puede estar la organización
            if 'asn_description' in whois_data:
                return whois_data['asn_description']
            
            # Buscar en objetos anidados
            objects = whois_data.get('objects', {})
            for obj_key, obj_data in objects.items():
                if isinstance(obj_data, dict):
                    contact = obj_data.get('contact', {})
                    if isinstance(contact, dict):
                        org = contact.get('name')
                        if org:
                            return org
                        
                        # Intentar con el campo 'description'
                        desc = obj_data.get('description')
                        if desc:
                            if isinstance(desc, list) and desc:
                                return desc[0]
                            return str(desc)
            
            # Buscar en net
            nets = whois_data.get('nets', [])
            if nets and len(nets) > 0:
                net = nets[0]
                if 'description' in net and net['description']:
                    return net['description']
                if 'name' in net and net['name']:
                    return net['name']
            
            return 'Unknown'
        except Exception:
            return 'Unknown'
    
    def _extract_network_info(self, whois_data: Dict) -> Dict:
        """Extrae información de red adicional"""
        try:
            result = {
                'asn': str(whois_data.get('asn', '')),
                'asn_cidr': whois_data.get('asn_cidr', ''),
                'asn_country_code': whois_data.get('asn_country_code', ''),
                'asn_date': whois_data.get('asn_date', ''),
                'asn_registry': whois_data.get('asn_registry', '')
            }
            
            # Extraer información de nets
            nets = whois_data.get('nets', [])
            if nets and len(nets) > 0:
                net = nets[0]
                result['net_range'] = net.get('range', '')
                result['net_name'] = net.get('name', '')
                result['net_country'] = net.get('country', '')
            
            return result
        except Exception:
            return {}
    
    def get_whois_info(self, ip: str, retry_attempts: int = 3) -> Optional[Dict]:
        """Obtiene información WHOIS de una IP"""
        
        if not self.enabled or not self.available:
            return None
        
        # Validar IP
        if not self._is_valid_ip(ip):
            print(f"✗ IP inválida: {ip}")
            return None
        
        # No consultar IPs privadas
        if self._is_private_ip(ip):
            return {
                'organization': 'Private IP',
                'asn': 'N/A',
                'asn_cidr': '',
                'asn_country_code': '',
                'asn_date': '',
                'asn_registry': 'Private',
                'net_range': '',
                'net_name': 'Private Network',
                'net_country': ''
            }
        
        attempts = 0
        last_error = None
        
        while attempts < retry_attempts:
            try:
                obj = self.IPWhois(ip, timeout=self.timeout)
                
                # Usar RDAP (más moderno y estructurado que WHOIS tradicional)
                try:
                    result = obj.lookup_rdap(depth=1)
                except Exception:
                    # Si RDAP falla, intentar con WHOIS tradicional
                    result = obj.lookup_whois()
                
                # Extraer información
                organization = self._extract_organization(result)
                network_info = self._extract_network_info(result)
                
                return {
                    'organization': organization,
                    **network_info
                }
                
            except Exception as e:
                last_error = e
                attempts += 1
                
                if attempts < retry_attempts:
                    time.sleep(2)
        
        print(f"✗ Error obteniendo WHOIS para {ip}: {last_error}")
        return None

