"""
Système de gateway WebSocket pour la communication entre agents
"""

import asyncio
import json
import logging
from typing import Dict, Set, Optional, Any
from datetime import datetime
import websockets
from websockets.server import WebSocketServerProtocol
from .config import WS_HOST, WS_PORT, MAX_CONNECTIONS
from .memory import SharedMemory

logger = logging.getLogger(__name__)

class WebSocketGateway:
    """Gateway WebSocket pour la communication temps réel entre agents"""
    
    def __init__(self):
        self.clients: Set[WebSocketServerProtocol] = set()
        self.agents: Dict[str, WebSocketServerProtocol] = {}
        self.memory = SharedMemory()
        self.server = None
        
    async def register_client(self, websocket: WebSocketServerProtocol):
        """Enregistrer un nouveau client"""
        self.clients.add(websocket)
        client_id = f"client_{len(self.clients)}"
        
        logger.info(f"Client connecté: {client_id}")
        
        # Envoyer message de bienvenue
        await self.send_message(websocket, {
            "type": "connection",
            "client_id": client_id,
            "timestamp": datetime.now().isoformat(),
            "status": "connected"
        })
        
        return client_id
    
    async def unregister_client(self, websocket: WebSocketServerProtocol):
        """Désenregistrer un client déconnecté"""
        self.clients.discard(websocket)
        
        # Retirer des agents enregistrés
        agents_to_remove = [
            agent_id for agent_id, ws in self.agents.items() 
            if ws == websocket
        ]
        
        for agent_id in agents_to_remove:
            del self.agents[agent_id]
            logger.info(f"Agent déconnecté: {agent_id}")
            
        logger.info(f"Client déconnecté")
    
    async def register_agent(self, agent_id: str, websocket: WebSocketServerProtocol):
        """Enregistrer un agent"""
        self.agents[agent_id] = websocket
        logger.info(f"Agent enregistré: {agent_id}")
        
        # Informer les autres agents
        await self.broadcast({
            "type": "agent_registered",
            "agent_id": agent_id,
            "timestamp": datetime.now().isoformat()
        }, exclude=websocket)
    
    async def send_message(self, websocket: WebSocketServerProtocol, message: dict):
        """Envoyer un message à un client spécifique"""
        try:
            await websocket.send(json.dumps(message))
        except Exception as e:
            logger.error(f"Erreur envoi message: {e}")
    
    async def broadcast(self, message: dict, exclude: Optional[WebSocketServerProtocol] = None):
        """Diffuser un message à tous les clients"""
        if self.clients:
            await asyncio.gather(
                *[self.send_message(client, message) 
                  for client in self.clients if client != exclude],
                return_exceptions=True
            )
    
    async def send_to_agent(self, agent_id: str, message: dict):
        """Envoyer un message à un agent spécifique"""
        if agent_id in self.agents:
            await self.send_message(self.agents[agent_id], message)
        else:
            logger.warning(f"Agent non trouvé: {agent_id}")
    
    async def handle_message(self, websocket: WebSocketServerProtocol, message: str):
        """Traiter un message reçu"""
        try:
            data = json.loads(message)
            msg_type = data.get("type")
            
            logger.info(f"Message reçu: {msg_type}")
            
            if msg_type == "register_agent":
                agent_id = data.get("agent_id")
                if agent_id:
                    await self.register_agent(agent_id, websocket)
                    
            elif msg_type == "agent_message":
                target_agent = data.get("target_agent")
                if target_agent:
                    await self.send_to_agent(target_agent, data)
                else:
                    # Diffuser à tous les agents
                    await self.broadcast(data)
                    
            elif msg_type == "memory_update":
                # Mettre à jour la mémoire partagée
                key = data.get("key")
                value = data.get("value")
                if key and value:
                    await self.memory.set(key, value)
                    
            elif msg_type == "memory_get":
                # Récupérer une valeur de la mémoire
                key = data.get("key")
                if key:
                    value = await self.memory.get(key)
                    await self.send_message(websocket, {
                        "type": "memory_response",
                        "key": key,
                        "value": value,
                        "timestamp": datetime.now().isoformat()
                    })
                    
            else:
                logger.warning(f"Type de message inconnu: {msg_type}")
                
        except json.JSONDecodeError:
            logger.error(f"Message JSON invalide: {message}")
        except Exception as e:
            logger.error(f"Erreur traitement message: {e}")
    
    async def handle_client(self, websocket: WebSocketServerProtocol, path: str = None):
        """Gérer une connexion client"""
        client_id = await self.register_client(websocket)
        
        try:
            async for message in websocket:
                await self.handle_message(websocket, message)
                
        except websockets.exceptions.ConnectionClosed:
            logger.info(f"Connexion fermée: {client_id}")
        except Exception as e:
            logger.error(f"Erreur client {client_id}: {e}")
        finally:
            await self.unregister_client(websocket)
    
    async def start(self):
        """Démarrer le serveur WebSocket"""
        logger.info(f"Démarrage gateway WebSocket sur {WS_HOST}:{WS_PORT}")
        
        self.server = await websockets.serve(
            self.handle_client,
            WS_HOST,
            WS_PORT,
            max_size=None
        )
        
        logger.info(f"Gateway WebSocket démarré sur ws://{WS_HOST}:{WS_PORT}")
        
        # Démarrer aussi le système de mémoire
        await self.memory.start()
        
        return self.server
    
    async def stop(self):
        """Arrêter le serveur WebSocket"""
        if self.server:
            self.server.close()
            await self.server.wait_closed()
            logger.info("Gateway WebSocket arrêté")
        
        # Arrêter la mémoire partagée
        await self.memory.stop()


async def main():
    """Fonction principale pour tester le gateway"""
    gateway = WebSocketGateway()
    
    try:
        await gateway.start()
        # Garder le serveur actif
        await asyncio.Future()  # Run forever
    except KeyboardInterrupt:
        logger.info("Arrêt demandé...")
    finally:
        await gateway.stop()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())