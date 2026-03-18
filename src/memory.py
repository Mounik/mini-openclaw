"""
Système de mémoire partagée pour les agents
"""

import json
import asyncio
import logging
from typing import Any, Optional, Dict
from pathlib import Path
from datetime import datetime
import aiofiles
from .config import MEMORY_FILE, MAX_MEMORY_SIZE

logger = logging.getLogger(__name__)

class SharedMemory:
    """Système de mémoire partagée entre agents"""
    
    def __init__(self):
        self.data: Dict[str, Any] = {}
        self.file_lock = asyncio.Lock()
        self.auto_save = True
        self._save_task: Optional[asyncio.Task] = None
        
    async def start(self):
        """Démarrer le système de mémoire"""
        await self.load()
        
        # Démarrer la tâche de sauvegarde automatique
        if self.auto_save:
            self._save_task = asyncio.create_task(self._auto_save_loop())
            
        logger.info("Système de mémoire partagée démarré")
    
    async def stop(self):
        """Arrêter le système de mémoire"""
        if self._save_task:
            self._save_task.cancel()
            try:
                await self._save_task
            except asyncio.CancelledError:
                pass
        
        # Sauvegarder avant l'arrêt
        await self.save()
        logger.info("Système de mémoire partagée arrêté")
    
    async def load(self):
        """Charger la mémoire depuis le fichier"""
        try:
            if MEMORY_FILE.exists():
                async with aiofiles.open(MEMORY_FILE, 'r', encoding='utf-8') as f:
                    content = await f.read()
                    self.data = json.loads(content)
                    logger.info(f"Mémoire chargée: {len(self.data)} entrées")
            else:
                # Créer le fichier s'il n'existe pas
                MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)
                self.data = {}
                await self.save()
                logger.info("Nouvelle mémoire créée")
                
        except Exception as e:
            logger.error(f"Erreur chargement mémoire: {e}")
            self.data = {}
    
    async def save(self):
        """Sauvegarder la mémoire dans le fichier"""
        async with self.file_lock:
            try:
                # Convertir en format JSON sérialisable
                data_to_save = {}
                for key, value in self.data.items():
                    try:
                        json.dumps(value)  # Test sérialisation
                        data_to_save[key] = value
                    except (TypeError, ValueError):
                        # Convertir en string si non sérialisable
                        data_to_save[key] = str(value)
                
                async with aiofiles.open(MEMORY_FILE, 'w', encoding='utf-8') as f:
                    await f.write(json.dumps(data_to_save, indent=2, default=str))
                    
                logger.debug(f"Mémoire sauvegardée: {len(data_to_save)} entrées")
                
            except Exception as e:
                logger.error(f"Erreur sauvegarde mémoire: {e}")
    
    async def _auto_save_loop(self):
        """Boucle de sauvegarde automatique"""
        try:
            while True:
                await asyncio.sleep(30)  # Sauvegarder toutes les 30 secondes
                await self.save()
        except asyncio.CancelledError:
            logger.debug("Tâche auto-save arrêtée")
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """Définir une valeur dans la mémoire"""
        entry = {
            "value": value,
            "timestamp": datetime.now().isoformat(),
            "ttl": ttl
        }
        
        self.data[key] = entry
        logger.debug(f"Mémoire SET: {key}")
        
        # Sauvegarder immédiatement si auto-save est désactivé
        if not self.auto_save:
            await self.save()
    
    async def get(self, key: str, default: Any = None) -> Any:
        """Récupérer une valeur de la mémoire"""
        entry = self.data.get(key)
        
        if entry is None:
            return default
        
        # Vérifier TTL
        if isinstance(entry, dict) and "ttl" in entry and entry["ttl"] is not None:
            timestamp = datetime.fromisoformat(entry["timestamp"])
            if (datetime.now() - timestamp).total_seconds() > entry["ttl"]:
                # Expiré
                del self.data[key]
                await self.save()
                return default
        
        # Retourner la valeur
        if isinstance(entry, dict) and "value" in entry:
            return entry["value"]
        else:
            # Format ancien ou simple
            return entry
    
    async def delete(self, key: str) -> bool:
        """Supprimer une entrée de la mémoire"""
        if key in self.data:
            del self.data[key]
            logger.debug(f"Mémoire DELETE: {key}")
            
            if not self.auto_save:
                await self.save()
            return True
        return False
    
    async def exists(self, key: str) -> bool:
        """Vérifier si une clé existe"""
        return key in self.data
    
    async def keys(self) -> list:
        """Obtenir toutes les clés"""
        return list(self.data.keys())
    
    async def clear(self):
        """Vider la mémoire"""
        self.data.clear()
        await self.save()
        logger.info("Mémoire vidée")
    
    async def get_stats(self) -> Dict[str, Any]:
        """Obtenir des statistiques sur la mémoire"""
        return {
            "total_keys": len(self.data),
            "memory_file": str(MEMORY_FILE),
            "file_exists": MEMORY_FILE.exists(),
            "file_size": MEMORY_FILE.stat().st_size if MEMORY_FILE.exists() else 0
        }