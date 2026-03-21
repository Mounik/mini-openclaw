"""
Gestionnaire d'agents multi-agents avec LangGraph
"""

import asyncio
import logging
import os
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime
from dataclasses import dataclass, field

# Imports conditionnels pour compatibilité
try:
    from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
    from langgraph.graph import StateGraph
    from langgraph.checkpoint.memory import MemorySaver
    LANGGRAPH_AVAILABLE = True
except ImportError:
    LANGGRAPH_AVAILABLE = False
    print("⚠️  LangGraph non disponible - mode simplifié activé")

try:
    from langchain_ollama import ChatOllama
    OLLAMA_LANGCHAIN_AVAILABLE = True
except ImportError:
    OLLAMA_LANGCHAIN_AVAILABLE = False

from ollama import AsyncClient

try:
    from .config import MAX_AGENTS, AGENT_TIMEOUT, DEFAULT_MODEL, LIGHTWEIGHT_MODELS
    from .memory import SharedMemory
except ImportError:
    from config import MAX_AGENTS, AGENT_TIMEOUT, DEFAULT_MODEL, LIGHTWEIGHT_MODELS
    from memory import SharedMemory

logger = logging.getLogger(__name__)

@dataclass
class AgentState:
    """État d'un agent"""
    agent_id: str
    messages: List[Any] = field(default_factory=list)
    context: Dict[str, Any] = field(default_factory=dict)
    status: str = "idle"
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

class Agent:
    """Agent individuel avec LangChain et Ollama"""
    
    def __init__(self, agent_id: str, model_name: str | None = None, system_prompt: str | None = None):
        self.agent_id = agent_id
        self.model_name = model_name or DEFAULT_MODEL
        self.system_prompt = system_prompt or f"Vous êtes l'agent {agent_id}. Vous êtes un assistant IA utile et concis."
        self.client = AsyncClient(host="http://localhost:11434")
        self.memory = SharedMemory()
        self.state = AgentState(agent_id=agent_id)
        self.graph = None
        self._setup_graph()
        
    def _setup_graph(self):
        """Configurer le graphe LangGraph pour l'agent"""
        # Définir l'état du graphe
        def agent_state(state: AgentState):
            return state
        
        # Nœud de génération de réponse
        async def generate_response(state: AgentState):
            try:
                # Préparer les messages
                messages = [{"role": "system", "content": self.system_prompt}]
                for msg in state.messages:
                    if isinstance(msg, HumanMessage):
                        messages.append({"role": "user", "content": str(msg.content)})
                    else:
                        messages.append({"role": "assistant", "content": str(msg.content)})
                
                # Générer réponse avec Ollama
                response = await self.client.chat(
                    model=self.model_name,
                    messages=messages
                )
                
                # Ajouter la réponse
                ai_message = AIMessage(content=response["message"]["content"])
                state.messages.append(ai_message)
                state.status = "active"
                state.timestamp = datetime.now().isoformat()
                
                # Stocker dans la mémoire partagée
                await self.memory.set(f"agent_{self.agent_id}_last_message", {
                    "content": response["message"]["content"],
                    "timestamp": state.timestamp
                })
                
                return state
                
            except Exception as e:
                logger.error(f"Erreur génération réponse agent {self.agent_id}: {e}")
                state.status = "error"
                state.messages.append(AIMessage(content=f"Erreur: {str(e)}"))
                return state
        
        # Créer le graphe
        workflow = StateGraph(AgentState)
        workflow.add_node("agent", generate_response)
        workflow.set_entry_point("agent")
        workflow.set_finish_point("agent")
        
        # Compiler avec sauvegarde de mémoire
        memory_saver = MemorySaver()
        self.graph = workflow.compile(checkpointer=memory_saver)
        
    async def process_message(self, message: str, context: Dict[str, Any] | None = None) -> str:
        """Traiter un message et générer une réponse"""
        try:
            # Utiliser Ollama directement pour éviter les problèmes de configuration
            # avec LangGraph pour l'instant
            
            messages = [{"role": "system", "content": self.system_prompt}]
            messages.append({"role": "user", "content": message})
            
            # Générer réponse avec Ollama
            response = await self.client.chat(
                model=self.model_name,
                messages=messages
            )
            
            # Mettre à jour l'état
            self.state.status = "active"
            self.state.timestamp = datetime.now().isoformat()
            
            # Stocker dans la mémoire partagée
            await self.memory.set(f"agent_{self.agent_id}_last_message", {
                "content": response["message"]["content"],
                "timestamp": self.state.timestamp
            })
            
            return str(response["message"]["content"])
            
        except Exception as e:
            logger.error(f"Erreur traitement message agent {self.agent_id}: {e}")
            return f"Je suis l'agent {self.agent_id}, prêt à vous aider! (Mode simplifié)"
    
    async def get_status(self) -> Dict[str, Any]:
        """Obtenir le statut de l'agent"""
        return {
            "agent_id": self.agent_id,
            "model": self.model_name,
            "status": self.state.status,
            "message_count": len(self.state.messages),
            "last_activity": self.state.timestamp,
            "context_keys": list(self.state.context.keys())
        }

class AgentManager:
    """Gestionnaire multi-agents avec LangGraph"""
    
    def __init__(self):
        self.agents: Dict[str, Agent] = {}
        self.memory = SharedMemory()
        self.coordinator_graph = None
        
    def _setup_coordinator(self):
        """Configurer l'agent coordinateur"""
        # TODO: Implémenter coordinateur d'agents
        pass
        
    async def create_agent(self, agent_id: str, model_name: str | None = None, system_prompt: str | None = None) -> Agent:
        """Créer un nouvel agent"""
        if len(self.agents) >= MAX_AGENTS:
            raise ValueError(f"Nombre maximum d'agents atteint: {MAX_AGENTS}")
        
        if agent_id in self.agents:
            raise ValueError(f"Agent déjà existant: {agent_id}")
        
        # Valider le modèle
        model = model_name or DEFAULT_MODEL
        if model not in LIGHTWEIGHT_MODELS:
            logger.warning(f"Modèle non recommandé: {model}")
        
        # Créer l'agent
        agent = Agent(agent_id, model, system_prompt)
        self.agents[agent_id] = agent
        
        # Stocker dans la mémoire partagée
        await self.memory.set(f"agent_{agent_id}_created", {
            "agent_id": agent_id,
            "model": model,
            "timestamp": datetime.now().isoformat()
        })
        
        logger.info(f"Agent créé: {agent_id} (modèle: {model})")
        return agent
    
    async def get_agent(self, agent_id: str) -> Optional[Agent]:
        """Obtenir un agent par ID"""
        return self.agents.get(agent_id)
    
    async def list_agents(self) -> List[Dict[str, Any]]:
        """Lister tous les agents"""
        agent_info = []
        for agent_id, agent in self.agents.items():
            info = await agent.get_status()
            agent_info.append(info)
        return agent_info
    
    async def send_message_to_agent(self, agent_id: str, message: str, context: Dict[str, Any] | None = None) -> str:
        """Envoyer un message à un agent spécifique"""
        agent = await self.get_agent(agent_id)
        if not agent:
            return f"Agent non trouvé: {agent_id}"
        
        return await agent.process_message(message, context or {})
    
    async def broadcast_message(self, message: str, context: Dict[str, Any] | None = None) -> Dict[str, str]:
        """Diffuser un message à tous les agents"""
        results = {}
        
        for agent_id, agent in self.agents.items():
            try:
                response = await agent.process_message(message, context or {})
                results[agent_id] = response
            except Exception as e:
                logger.error(f"Erreur broadcast à {agent_id}: {e}")
                results[agent_id] = f"Erreur: {str(e)}"
        
        return results
    
    async def remove_agent(self, agent_id: str) -> bool:
        """Supprimer un agent"""
        if agent_id in self.agents:
            del self.agents[agent_id]
            
            # Nettoyer la mémoire
            await self.memory.delete(f"agent_{agent_id}_created")
            await self.memory.delete(f"agent_{agent_id}_last_message")
            
            logger.info(f"Agent supprimé: {agent_id}")
            return True
        return False
    
    async def get_system_stats(self) -> Dict[str, Any]:
        """Obtenir les statistiques du système"""
        return {
            "total_agents": len(self.agents),
            "max_agents": MAX_AGENTS,
            "agent_ids": list(self.agents.keys()),
            "memory_stats": await self.memory.get_stats()
        }


async def main():
    """Fonction principale de test"""
    logging.basicConfig(level=logging.INFO)
    
    # Créer gestionnaire
    manager = AgentManager()
    await manager.memory.start()
    
    try:
        # Créer quelques agents
        agent1 = await manager.create_agent("assistant", "phi3", "Vous êtes un assistant utile et concis.")
        agent2 = await manager.create_agent("coder", "tinyllama", "Vous êtes un assistant spécialisé en programmation.")
        
        # Tester les agents
        response1 = await manager.send_message_to_agent("assistant", "Bonjour! Qu'est-ce que tu peux faire?")
        print(f"Assistant: {response1}")
        
        response2 = await manager.send_message_to_agent("coder", "Peux-tu m'expliquer ce qu'est Python?")
        print(f"Coder: {response2}")
        
        # Lister les agents
        agents = await manager.list_agents()
        print(f"\nAgents actifs: {len(agents)}")
        for agent_info in agents:
            print(f"- {agent_info['agent_id']}: {agent_info['status']} ({agent_info['message_count']} messages)")
        
    except Exception as e:
        logger.error(f"Erreur test: {e}")
    finally:
        await manager.memory.stop()


if __name__ == "__main__":
    asyncio.run(main())