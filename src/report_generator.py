"""Generador de reportes y estadísticas agregadas"""

import csv
import json
from typing import Dict, List, Any
from collections import Counter
import os


class ReportGenerator:
    """Genera reportes estadísticos a partir de los datos procesados"""
    
    def __init__(self):
        self.data: List[Dict] = []
    
    def load_data(self, csv_file: str):
        """Carga los datos desde el archivo CSV"""
        if not os.path.exists(csv_file):
            print(f"⚠ Archivo no encontrado: {csv_file}")
            return
        
        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                self.data = list(reader)
            
            print(f"✓ Cargados {len(self.data)} registros desde {csv_file}")
        except Exception as e:
            print(f"✗ Error cargando datos: {e}")
    
    def _calculate_percentages(self, counter: Counter, total: int) -> Dict[str, Dict]:
        """Calcula porcentajes a partir de un contador"""
        result = {}
        for key, count in counter.most_common():
            percentage = (count / total * 100) if total > 0 else 0
            result[key] = {
                'count': count,
                'percentage': round(percentage, 2)
            }
        return result
    
    def _get_top_items(self, data: Dict[str, Dict], top_n: int = 20) -> Dict[str, Dict]:
        """Obtiene los top N items ordenados por count"""
        sorted_items = sorted(data.items(), key=lambda x: x[1]['count'], reverse=True)
        return dict(sorted_items[:top_n])
    
    def generate_statistics(self) -> Dict[str, Any]:
        """Genera estadísticas agregadas de los datos"""
        
        if not self.data:
            print("⚠ No hay datos para generar estadísticas")
            return {}
        
        # Filtrar solo registros exitosos
        successful_data = [d for d in self.data if d.get('success') == 'True']
        total = len(successful_data)
        
        if total == 0:
            print("⚠ No hay registros exitosos para generar estadísticas")
            return {}
        
        # Contadores
        countries = Counter()
        cities = Counter()
        organizations = Counter()
        isps = Counter()
        asns = Counter()
        timezones = Counter()
        
        # Procesar datos
        for record in successful_data:
            country = record.get('country', 'Unknown')
            city = record.get('city', 'Unknown')
            org = record.get('organization', 'Unknown')
            isp = record.get('isp', 'Unknown')
            asn = record.get('asn', 'Unknown')
            timezone = record.get('timezone', 'Unknown')
            
            if country and country != 'Unknown':
                countries[country] += 1
            
            if city and city != 'Unknown':
                # Incluir país en la ciudad para mejor contexto
                city_key = f"{city}, {record.get('country', '')}"
                cities[city_key] += 1
            
            if org and org != 'Unknown':
                organizations[org] += 1
            
            if isp and isp != 'Unknown':
                isps[isp] += 1
            
            if asn and asn != 'Unknown' and asn != '':
                asns[asn] += 1
            
            if timezone and timezone != 'Unknown' and timezone != '':
                timezones[timezone] += 1
        
        # Calcular porcentajes
        statistics = {
            'summary': {
                'total_ips': len(self.data),
                'successful_ips': total,
                'failed_ips': len(self.data) - total,
                'unique_countries': len(countries),
                'unique_cities': len(cities),
                'unique_organizations': len(organizations),
                'unique_isps': len(isps),
                'unique_asns': len(asns)
            },
            'by_country': self._calculate_percentages(countries, total),
            'by_city': self._get_top_items(
                self._calculate_percentages(cities, total),
                top_n=50
            ),
            'by_organization': self._get_top_items(
                self._calculate_percentages(organizations, total),
                top_n=50
            ),
            'by_isp': self._get_top_items(
                self._calculate_percentages(isps, total),
                top_n=30
            ),
            'by_asn': self._get_top_items(
                self._calculate_percentages(asns, total),
                top_n=30
            ),
            'by_timezone': self._calculate_percentages(timezones, total)
        }
        
        return statistics
    
    def save_statistics(self, output_file: str, statistics: Dict = None):
        """Guarda las estadísticas en un archivo JSON"""
        
        if statistics is None:
            statistics = self.generate_statistics()
        
        if not statistics:
            return
        
        # Crear directorio si no existe
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(statistics, f, indent=2, ensure_ascii=False)
            
            print(f"✓ Estadísticas guardadas en {output_file}")
        except Exception as e:
            print(f"✗ Error guardando estadísticas: {e}")
    
    def print_summary(self, statistics: Dict = None):
        """Imprime un resumen de las estadísticas en consola"""
        
        if statistics is None:
            statistics = self.generate_statistics()
        
        if not statistics:
            return
        
        summary = statistics.get('summary', {})
        by_country = statistics.get('by_country', {})
        by_city = statistics.get('by_city', {})
        by_org = statistics.get('by_organization', {})
        
        print(f"\n{'='*70}")
        print(f"{'RESUMEN DE ESTADÍSTICAS':^70}")
        print(f"{'='*70}\n")
        
        # Resumen general
        print(f"📊 RESUMEN GENERAL")
        print(f"  Total de IPs: {summary.get('total_ips', 0)}")
        print(f"  IPs exitosas: {summary.get('successful_ips', 0)}")
        print(f"  IPs fallidas: {summary.get('failed_ips', 0)}")
        print(f"  Países únicos: {summary.get('unique_countries', 0)}")
        print(f"  Ciudades únicas: {summary.get('unique_cities', 0)}")
        print(f"  Organizaciones únicas: {summary.get('unique_organizations', 0)}")
        
        # Top países
        print(f"\n🌍 TOP 10 PAÍSES")
        print(f"  {'-'*66}")
        print(f"  {'País':<30} {'Count':>10} {'Porcentaje':>12}")
        print(f"  {'-'*66}")
        
        for i, (country, data) in enumerate(list(by_country.items())[:10], 1):
            count = data['count']
            pct = data['percentage']
            bar = '█' * int(pct / 2)
            print(f"  {country:<30} {count:>10} {pct:>11.2f}% {bar}")
        
        # Top ciudades
        print(f"\n🏙️  TOP 10 CIUDADES")
        print(f"  {'-'*66}")
        print(f"  {'Ciudad':<30} {'Count':>10} {'Porcentaje':>12}")
        print(f"  {'-'*66}")
        
        for i, (city, data) in enumerate(list(by_city.items())[:10], 1):
            count = data['count']
            pct = data['percentage']
            bar = '█' * int(pct / 2)
            print(f"  {city:<30} {count:>10} {pct:>11.2f}% {bar}")
        
        # Top organizaciones
        print(f"\n🏢 TOP 10 ORGANIZACIONES")
        print(f"  {'-'*66}")
        print(f"  {'Organización':<30} {'Count':>10} {'Porcentaje':>12}")
        print(f"  {'-'*66}")
        
        for i, (org, data) in enumerate(list(by_org.items())[:10], 1):
            count = data['count']
            pct = data['percentage']
            bar = '█' * int(pct / 2)
            # Truncar nombre si es muy largo
            org_display = org[:28] + '..' if len(org) > 30 else org
            print(f"  {org_display:<30} {count:>10} {pct:>11.2f}% {bar}")
        
        print(f"\n{'='*70}\n")

