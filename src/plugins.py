"""
Système de plugins extensible
"""

import os
import sys
import asyncio
import importlib
import importlib.util
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Callable
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

from .config import PLUGINS_DIR, AUTOLOAD_PLUGINS

logger = logging.getLogger(__name__)

@dataclass
class PluginInfo:
    """Informations sur un plugin"""
    name: str
    version: str
    description: str
    author: str
    enabled: bool = True
    path: Path | None = None

class BasePlugin(ABC):
    """Classe de base pour les plugins"""
    
    def __init__(self):
        self.name = self.__class__.__name__
        self.version = "1.0.0"
        self.description = "Plugin de base"
        self.author = "Unknown"
        self.enabled = True
        
    @abstractmethod
    async def initialize(self) -> bool:
        """Initialiser le plugin"""
        pass
    
    @abstractmethod
    async def execute(self, *args, **kwargs) -> Any:
        """Exécuter la fonction principale du plugin"""
        pass
    
    async def shutdown(self):
        """Arrêter le plugin"""
        pass
    
    def get_info(self) -> PluginInfo:
        """Obtenir les informations du plugin"""
        return PluginInfo(
            name=self.name,
            version=self.version,
            description=self.description,
            author=self.author,
            enabled=self.enabled
        )

class PluginManager:
    """Gestionnaire de plugins"""
    
    def __init__(self):
        self.plugins: Dict[str, BasePlugin] = {}
        self.plugin_infos: Dict[str, PluginInfo] = {}
        self.hooks: Dict[str, List[Callable]] = {}
        
    async def load_plugin(self, plugin_path: Path) -> bool:
        """Charger un plugin depuis un fichier"""
        try:
            # Vérifier que le fichier existe
            if not plugin_path.exists():
                logger.error(f"Plugin non trouvé: {plugin_path}")
                return False
            
            # Charger le module
            spec = importlib.util.spec_from_file_location(
                plugin_path.stem, plugin_path
            )
            if spec is None or spec.loader is None:
                logger.error(f"Spec invalide pour {plugin_path}")
                return False
            
            module = importlib.util.module_from_spec(spec)
            
            # Ajouter au système de modules
            sys.modules[plugin_path.stem] = module
            spec.loader.exec_module(module)
            
            # Trouver les classes de plugin
            plugin_classes = []
            for item_name in dir(module):
                item = getattr(module, item_name)
                if (isinstance(item, type) and 
                    issubclass(item, BasePlugin) and 
                    item != BasePlugin):
                    plugin_classes.append(item)
            
            if not plugin_classes:
                logger.warning(f"Aucune classe plugin trouvée dans {plugin_path}")
                return False
            
            # Instancier et initialiser les plugins
            for plugin_class in plugin_classes:
                try:
                    plugin = plugin_class()
                    success = await plugin.initialize()
                    
                    if success:
                        self.plugins[plugin.name] = plugin
                        self.plugin_infos[plugin.name] = plugin.get_info()
                        logger.info(f"Plugin chargé: {plugin.name}")
                    else:
                        logger.warning(f"Plugin échec initialisation: {plugin.name}")
                        
                except Exception as e:
                    logger.error(f"Erreur instanciation plugin {plugin_class.__name__}: {e}")
            
            return True
            
        except Exception as e:
            logger.error(f"Erreur chargement plugin {plugin_path}: {e}")
            return False
    
    async def load_plugins_from_directory(self, directory: Path | None = None) -> int:
        """Charger tous les plugins d'un répertoire"""
        if directory is None:
            directory = PLUGINS_DIR
        
        if not directory.exists():
            logger.warning(f"Répertoire plugins non trouvé: {directory}")
            return 0
        
        loaded_count = 0
        
        # Chercher les fichiers Python
        for plugin_file in directory.glob("*.py"):
            if plugin_file.name.startswith("__"):
                continue
                
            logger.info(f"Chargement plugin: {plugin_file}")
            if await self.load_plugin(plugin_file):
                loaded_count += 1
        
        logger.info(f"Plugins chargés: {loaded_count}")
        return loaded_count
    
    async def get_plugin(self, name: str) -> Optional[BasePlugin]:
        """Obtenir un plugin par nom"""
        return self.plugins.get(name)
    
    async def list_plugins(self) -> List[PluginInfo]:
        """Lister tous les plugins disponibles"""
        return list(self.plugin_infos.values())
    
    async def execute_plugin(self, name: str, *args, **kwargs) -> Any:
        """Exécuter un plugin"""
        plugin = await self.get_plugin(name)
        if not plugin:
            raise ValueError(f"Plugin non trouvé: {name}")
        
        if not plugin.enabled:
            raise ValueError(f"Plugin désactivé: {name}")
        
        return await plugin.execute(*args, **kwargs)
    
    async def enable_plugin(self, name: str) -> bool:
        """Activer un plugin"""
        plugin = await self.get_plugin(name)
        if plugin:
            plugin.enabled = True
            self.plugin_infos[name].enabled = True
            logger.info(f"Plugin activé: {name}")
            return True
        return False
    
    async def disable_plugin(self, name: str) -> bool:
        """Désactiver un plugin"""
        plugin = await self.get_plugin(name)
        if plugin:
            plugin.enabled = False
            self.plugin_infos[name].enabled = False
            logger.info(f"Plugin désactivé: {name}")
            return True
        return False
    
    async def unload_plugin(self, name: str) -> bool:
        """Décharger un plugin"""
        plugin = await self.get_plugin(name)
        if plugin:
            await plugin.shutdown()
            del self.plugins[name]
            del self.plugin_infos[name]
            logger.info(f"Plugin déchargé: {name}")
            return True
        return False
    
    def register_hook(self, hook_name: str, callback: Callable):
        """Enregistrer un hook"""
        if hook_name not in self.hooks:
            self.hooks[hook_name] = []
        self.hooks[hook_name].append(callback)
        logger.debug(f"Hook enregistré: {hook_name}")
    
    async def trigger_hook(self, hook_name: str, *args, **kwargs):
        """Déclencher un hook"""
        if hook_name in self.hooks:
            for callback in self.hooks[hook_name]:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback(*args, **kwargs)
                    else:
                        callback(*args, **kwargs)
                except Exception as e:
                    logger.error(f"Erreur hook {hook_name}: {e}")
    
    async def shutdown_all(self):
        """Arrêter tous les plugins"""
        for name, plugin in list(self.plugins.items()):
            try:
                await plugin.shutdown()
                logger.info(f"Plugin arrêté: {name}")
            except Exception as e:
                logger.error(f"Erreur arrêt plugin {name}: {e}")
        
        self.plugins.clear()
        self.plugin_infos.clear()


# Plugins de base intégrés
class EchoPlugin(BasePlugin):
    """Plugin echo pour tester le système"""
    
    def __init__(self):
        super().__init__()
        self.name = "EchoPlugin"
        self.version = "1.0.0"
        self.description = "Plugin de test qui renvoie les messages"
        self.author = "Mini-OpenClaw"
    
    async def initialize(self) -> bool:
        logger.info("EchoPlugin initialisé")
        return True
    
    async def execute(self, message: str, **kwargs) -> str:
        return f"Echo: {message}"

class StatsPlugin(BasePlugin):
    """Plugin de statistiques"""
    
    def __init__(self):
        super().__init__()
        self.name = "StatsPlugin"
        self.version = "1.0.0"
        self.description = "Plugin de statistiques système"
        self.author = "Mini-OpenClaw"
    
    async def initialize(self) -> bool:
        logger.info("StatsPlugin initialisé")
        return True
    
    async def execute(self, **kwargs) -> dict:
        try:
            import psutil
            
            return {
                "cpu_percent": psutil.cpu_percent(),
                "memory_percent": psutil.virtual_memory().percent,
                "disk_usage": psutil.disk_usage('/').percent,
                "timestamp": datetime.now().isoformat()
            }
        except ImportError:
            return {
                "cpu_percent": "N/A (psutil non installé)",
                "memory_percent": "N/A (psutil non installé)", 
                "disk_usage": "N/A (psutil non installé)",
                "timestamp": datetime.now().isoformat()
            }


async def main():
    """Fonction principale de test"""
    logging.basicConfig(level=logging.INFO)
    
    # Créer gestionnaire
    manager = PluginManager()
    
    # Charger plugins intégrés
    echo_plugin = EchoPlugin()
    await echo_plugin.initialize()
    manager.plugins["EchoPlugin"] = echo_plugin
    manager.plugin_infos["EchoPlugin"] = echo_plugin.get_info()
    
    stats_plugin = StatsPlugin()
    await stats_plugin.initialize()
    manager.plugins["StatsPlugin"] = stats_plugin
    manager.plugin_infos["StatsPlugin"] = stats_plugin.get_info()
    
    try:
        # Tester plugins
        echo_result = await manager.execute_plugin("EchoPlugin", message="Bonjour!")
        print(f"Echo result: {echo_result}")
        
        stats_result = await manager.execute_plugin("StatsPlugin")
        print(f"Stats result: {stats_result}")
        
        # Lister plugins
        plugins = await manager.list_plugins()
        print(f"\nPlugins disponibles: {len(plugins)}")
        for plugin_info in plugins:
            print(f"- {plugin_info.name}: {plugin_info.description}")
        
    except Exception as e:
        logger.error(f"Erreur test: {e}")
    finally:
        await manager.shutdown_all()


if __name__ == "__main__":
    asyncio.run(main())