#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de prueba para verificar la instalación y funcionamiento básico
del IP WHOIS Crawler
"""

import sys
import os

def test_imports():
    """Prueba que todos los módulos necesarios estén instalados"""
    print("🧪 Probando importaciones...")
    
    try:
        import requests
        print("  ✓ requests")
    except ImportError:
        print("  ✗ requests no instalado")
        return False
    
    try:
        import yaml
        print("  ✓ PyYAML")
    except ImportError:
        print("  ✗ PyYAML no instalado")
        return False
    
    try:
        from ipwhois import IPWhois
        print("  ✓ ipwhois")
    except ImportError:
        print("  ✗ ipwhois no instalado")
        return False
    
    return True


def test_structure():
    """Verifica que la estructura de carpetas esté completa"""
    print("\n📁 Verificando estructura de carpetas...")
    
    required_dirs = [
        'config',
        'data/input',
        'output/raw',
        'output/reports',
        'logs',
        'src'
    ]
    
    all_exist = True
    for directory in required_dirs:
        exists = os.path.exists(directory)
        status = "✓" if exists else "✗"
        print(f"  {status} {directory}")
        if not exists:
            all_exist = False
    
    return all_exist


def test_config():
    """Verifica que el archivo de configuración exista y sea válido"""
    print("\n⚙️  Verificando configuración...")
    
    config_file = 'config/config.yaml'
    
    if not os.path.exists(config_file):
        print(f"  ✗ {config_file} no encontrado")
        return False
    
    try:
        import yaml
        with open(config_file, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        # Verificar secciones principales
        required_sections = ['input', 'output', 'processing', 'rate_limiting', 'geo_services']
        for section in required_sections:
            if section in config:
                print(f"  ✓ Sección '{section}' presente")
            else:
                print(f"  ✗ Sección '{section}' faltante")
                return False
        
        return True
    except Exception as e:
        print(f"  ✗ Error leyendo configuración: {e}")
        return False


def test_modules():
    """Verifica que los módulos del proyecto sean importables"""
    print("\n📦 Verificando módulos del proyecto...")
    
    sys.path.insert(0, os.path.abspath('.'))
    
    modules = [
        'src.whois_client',
        'src.geo_client',
        'src.progress_manager',
        'src.ip_processor',
        'src.report_generator'
    ]
    
    all_ok = True
    for module in modules:
        try:
            __import__(module)
            print(f"  ✓ {module}")
        except Exception as e:
            print(f"  ✗ {module}: {e}")
            all_ok = False
    
    return all_ok


def test_basic_functionality():
    """Prueba funcionalidad básica con una IP de prueba"""
    print("\n🔍 Probando funcionalidad básica...")
    
    try:
        sys.path.insert(0, os.path.abspath('.'))
        
        from src.geo_client import GeoClient
        from src.whois_client import WhoisClient
        
        # Configuración mínima
        geo_services = [
            {
                'name': 'ip-api',
                'url': 'http://ip-api.com/json/{ip}',
                'enabled': True,
                'rate_limit': 45
            }
        ]
        
        geo_client = GeoClient(geo_services)
        whois_client = WhoisClient()
        
        # Probar con IP pública conocida (Google DNS)
        test_ip = "8.8.8.8"
        print(f"\n  Probando con IP: {test_ip}")
        
        # Test geolocalización
        print("  → Consultando geolocalización...")
        geo_info = geo_client.get_geo_info(test_ip)
        if geo_info:
            print(f"    ✓ País: {geo_info.get('country', 'Unknown')}")
            print(f"    ✓ Ciudad: {geo_info.get('city', 'Unknown')}")
        else:
            print("    ⚠ No se obtuvo información de geolocalización")
        
        # Test WHOIS
        print("  → Consultando WHOIS...")
        whois_info = whois_client.get_whois_info(test_ip)
        if whois_info:
            print(f"    ✓ Organización: {whois_info.get('organization', 'Unknown')}")
        else:
            print("    ⚠ No se obtuvo información WHOIS")
        
        return True
        
    except Exception as e:
        print(f"  ✗ Error en prueba funcional: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Ejecuta todas las pruebas"""
    print("\n" + "="*70)
    print(" "*15 + "TEST DE INSTALACIÓN - IP WHOIS CRAWLER")
    print("="*70 + "\n")
    
    tests = [
        ("Importaciones", test_imports),
        ("Estructura", test_structure),
        ("Configuración", test_config),
        ("Módulos", test_modules),
        ("Funcionalidad", test_basic_functionality)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n✗ Error en test {name}: {e}")
            results.append((name, False))
    
    # Resumen
    print("\n" + "="*70)
    print("RESUMEN DE PRUEBAS")
    print("="*70 + "\n")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status} - {name}")
    
    print(f"\n{'─'*70}")
    print(f"Resultado: {passed}/{total} pruebas pasadas")
    print(f"{'─'*70}\n")
    
    if passed == total:
        print("🎉 ¡Todo está correctamente instalado y funcionando!")
        print("   Puedes comenzar a usar el crawler con: python src/main.py\n")
        return 0
    else:
        print("⚠  Hay problemas con la instalación.")
        print("   Por favor, revisa los errores anteriores y:")
        print("   1. Instala las dependencias: pip install -r requirements.txt")
        print("   2. Verifica la estructura de carpetas")
        print("   3. Revisa que todos los archivos estén presentes\n")
        return 1


if __name__ == '__main__':
    sys.exit(main())

