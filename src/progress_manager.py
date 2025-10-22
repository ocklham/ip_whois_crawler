"""Gestor de progreso para rastreo y reanudación de procesamiento"""

import json
import os
from typing import Dict, Set, Any
from datetime import datetime
import threading


class ProgressManager:
    """Gestiona el progreso del procesamiento de IPs"""
    
    def __init__(self, progress_file: str):
        self.progress_file = progress_file
        self.lock = threading.Lock()
        self.processed_ips: Set[str] = set()
        self.failed_ips: Set[str] = set()
        self.total_ips: int = 0
        self.start_time: str = ""
        self.last_update: str = ""
        
        # Crear directorio si no existe
        os.makedirs(os.path.dirname(progress_file), exist_ok=True)
        
        # Cargar progreso existente
        self._load_progress()
    
    def _load_progress(self):
        """Carga el progreso desde el archivo"""
        if os.path.exists(self.progress_file):
            try:
                with open(self.progress_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.processed_ips = set(data.get('processed_ips', []))
                    self.failed_ips = set(data.get('failed_ips', []))
                    self.total_ips = data.get('total_ips', 0)
                    self.start_time = data.get('start_time', '')
                    self.last_update = data.get('last_update', '')
                    print(f"✓ Progreso cargado: {len(self.processed_ips)}/{self.total_ips} IPs procesadas")
            except Exception as e:
                print(f"⚠ Error cargando progreso: {e}. Iniciando desde cero.")
    
    def save_progress(self):
        """Guarda el progreso actual en el archivo"""
        with self.lock:
            try:
                data = {
                    'processed_ips': list(self.processed_ips),
                    'failed_ips': list(self.failed_ips),
                    'total_ips': self.total_ips,
                    'start_time': self.start_time,
                    'last_update': datetime.now().isoformat()
                }
                
                with open(self.progress_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
            except Exception as e:
                print(f"⚠ Error guardando progreso: {e}")
    
    def mark_processed(self, ip: str):
        """Marca una IP como procesada"""
        with self.lock:
            self.processed_ips.add(ip)
    
    def mark_failed(self, ip: str):
        """Marca una IP como fallida"""
        with self.lock:
            self.failed_ips.add(ip)
    
    def is_processed(self, ip: str) -> bool:
        """Verifica si una IP ya fue procesada"""
        return ip in self.processed_ips
    
    def set_total(self, total: int):
        """Establece el total de IPs a procesar"""
        self.total_ips = total
        if not self.start_time:
            self.start_time = datetime.now().isoformat()
    
    def get_pending_ips(self, all_ips: list) -> list:
        """Retorna las IPs que aún no han sido procesadas"""
        return [ip for ip in all_ips if not self.is_processed(ip)]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Retorna estadísticas del progreso"""
        processed = len(self.processed_ips)
        failed = len(self.failed_ips)
        total = self.total_ips
        
        return {
            'total': total,
            'processed': processed,
            'failed': failed,
            'pending': total - processed,
            'success_rate': (processed - failed) / processed * 100 if processed > 0 else 0,
            'progress_percentage': processed / total * 100 if total > 0 else 0
        }
    
    def clear(self):
        """Limpia el progreso guardado"""
        if os.path.exists(self.progress_file):
            os.remove(self.progress_file)
        self.processed_ips.clear()
        self.failed_ips.clear()
        self.total_ips = 0
        self.start_time = ""
        self.last_update = ""

