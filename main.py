"""
Point d'entrée principal de Mini-OpenClaw
"""

import asyncio
import logging
import signal
import sys
from pathlib import Path

# Charger les variables d'environnement depuis .env
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv non installé

# Support both script execution and module import
try:
    from .src.gateway import WebSocketGateway
    from .src.agents import AgentManager
    from .src.plugins import PluginManager
    from .src.memory import SharedMemory
    from .src.config import LOG_FILE, LOG_LEVEL
except ImportError:
    from src.gateway import WebSocketGateway
    from src.agents import AgentManager
    from src.plugins import PluginManager
    from src.memory import SharedMemory
    from src.config import LOG_FILE, LOG_LEVEL

def setup_logging():
    """Configurer le logging"""
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(LOG_FILE),
            logging.StreamHandler(sys.stdout)
        ]
    )

class MiniOpenClaw:
    """Application principale Mini-OpenClaw"""
    
    def __init__(self):
        self.gateway: WebSocketGateway | None = None
        self.agent_manager: AgentManager | None = None
        self.plugin_manager: PluginManager | None = None
        self.memory: SharedMemory | None = None
        self.running = False
        
    async def start(self):
        """Démarrer l'application"""
        setup_logging()
        logger = logging.getLogger(__name__)
        
        logger.info("Démarrage Mini-OpenClaw...")
        
        # Mémoire partagée
        self.memory = SharedMemory()
        await self.memory.start()
        logger.info("Mémoire partagée démarrée")
        
        # Gestionnaire d'agents
        self.agent_manager = AgentManager()
        logger.info("Gestionnaire d'agents prêt")
        
        # Gateway WebSocket
        self.gateway = WebSocketGateway()
        await self.gateway.start()
        logger.info(f"Gateway WebSocket démarré sur ws://localhost:8765")
        
        # Gestionnaire de plugins
        self.plugin_manager = PluginManager()
        plugins_loaded = await self.plugin_manager.load_plugins_from_directory()
        logger.info(f"Plugins chargés: {plugins_loaded}")
        
        # Créer un agent par défaut
        try:
            default_agent = await self.agent_manager.create_agent(
                "assistant", "phi3", "Vous êtes l'assistant principal de Mini-OpenClaw."
            )
            logger.info("Agent par défaut créé: assistant")
        except Exception as e:
            logger.warning(f"Impossible de créer l'agent par défaut: {e}")
        
        self.running = True
        logger.info("Mini-OpenClaw démarré avec succès!")
        
        # Garder l'application active
        try:
            await asyncio.Future()  # Run forever
        except asyncio.CancelledError:
            logger.info("Arrêt demandé...")
    
    async def stop(self):
        """Arrêter l'application"""
        logger = logging.getLogger(__name__)
        logger.info("Arrêt Mini-OpenClaw...")
        
        self.running = False
        
        if self.gateway:
            await self.gateway.stop()
        if self.memory:
            await self.memory.stop()
        if self.plugin_manager:
            await self.plugin_manager.shutdown_all()
        
        logger.info("Mini-OpenClaw arrêté")
    
    def handle_signal(self, signum, frame):
        """Gérer les signaux d'arrêt"""
        logger = logging.getLogger(__name__)
        logger.info(f"Signal reçu: {signum}")
        self.running = False

async def main():
    """Fonction principale"""
    app = MiniOpenClaw()
    
    loop = asyncio.get_running_loop()
    
    for sig in [signal.SIGINT, signal.SIGTERM]:
        loop.add_signal_handler(sig, lambda: asyncio.create_task(app.stop()))
    
    try:
        await app.start()
    except KeyboardInterrupt:
        pass
    finally:
        await app.stop()

if __name__ == "__main__":
    asyncio.run(main())