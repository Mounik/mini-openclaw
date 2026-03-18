"""
Tests pour Mini-OpenClaw
"""

import asyncio
import pytest
import json
from pathlib import Path
from datetime import datetime

# Importer les composants
from src.memory import SharedMemory
from src.plugins import PluginManager, EchoPlugin
from src.agents import AgentManager

async def test_shared_memory():
    """Tester le système de mémoire partagée"""
    memory = SharedMemory()
    await memory.start()
    
    try:
        # Test écriture/lecture
        await memory.set("test_key", "test_value")
        value = await memory.get("test_key")
        assert value == "test_value"
        
        # Test suppression
        deleted = await memory.delete("test_key")
        assert deleted is True
        
        # Test clé inexistante
        value = await memory.get("non_existent")
        assert value is None
        
        print("✓ Tests mémoire réussis")
        
    finally:
        await memory.stop()

async def test_plugins():
    """Tester le système de plugins"""
    manager = PluginManager()
    
    # Créer plugin de test
    echo_plugin = EchoPlugin()
    await echo_plugin.initialize()
    manager.plugins["EchoPlugin"] = echo_plugin
    manager.plugin_infos["EchoPlugin"] = echo_plugin.get_info()
    
    # Test exécution
    result = await manager.execute_plugin("EchoPlugin", message="Hello!")
    assert result == "Echo: Hello!"
    
    # Test liste plugins
    plugins = await manager.list_plugins()
    assert len(plugins) == 1
    assert plugins[0].name == "EchoPlugin"
    
    print("✓ Tests plugins réussis")
    await manager.shutdown_all()

async def test_agents():
    """Tester le système d'agents"""
    manager = AgentManager()
    await manager.memory.start()
    
    try:
        # Créer un agent
        agent = await manager.create_agent("test_agent", "phi3", "Test agent")
        assert agent.agent_id == "test_agent"
        
        # Tester statut
        status = await agent.get_status()
        assert status["agent_id"] == "test_agent"
        
        # Lister agents
        agents = await manager.list_agents()
        assert len(agents) == 1
        assert agents[0]["agent_id"] == "test_agent"
        
        print("✓ Tests agents réussis")
        
    finally:
        await manager.memory.stop()

async def run_all_tests():
    """Exécuter tous les tests"""
    print("🧪 Exécution des tests Mini-OpenClaw...")
    
    try:
        await test_shared_memory()
        await test_plugins()
        await test_agents()
        
        print("\n🎉 Tous les tests ont réussi!")
        
    except Exception as e:
        print(f"\n❌ Test échoué: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(run_all_tests())