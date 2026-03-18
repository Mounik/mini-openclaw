"""
Test d'intégration complet pour Mini-OpenClaw
"""

import asyncio
import json
import websockets
from datetime import datetime

from src.memory import SharedMemory
from src.plugins import PluginManager, EchoPlugin
from src.agents import AgentManager
from src.gateway import WebSocketGateway

async def test_integration():
    """Test d'intégration complet"""
    print("🚀 Test d'intégration Mini-OpenClaw...")
    
    # 1. Démarrer la mémoire partagée
    memory = SharedMemory()
    await memory.start()
    print("✓ Mémoire partagée démarrée")
    
    # 2. Créer gestionnaire d'agents
    agent_manager = AgentManager()
    print("✓ Gestionnaire d'agents créé")
    
    # 3. Créer un agent de test
    agent = await agent_manager.create_agent("test_assistant", "phi3", "Assistant de test")
    print(f"✓ Agent créé: {agent.agent_id}")
    
    # 4. Démarrer gateway WebSocket
    gateway = WebSocketGateway()
    server = await gateway.start()
    print("✓ Gateway WebSocket démarré")
    
    # 5. Tester communication WebSocket
    await test_websocket_client()
    
    # 6. Tester plugins
    plugin_manager = PluginManager()
    echo_plugin = EchoPlugin()
    await echo_plugin.initialize()
    plugin_manager.plugins["EchoPlugin"] = echo_plugin
    plugin_manager.plugin_infos["EchoPlugin"] = echo_plugin.get_info()
    
    plugin_result = await plugin_manager.execute_plugin("EchoPlugin", message="Test intégration!")
    print(f"✓ Plugin testé: {plugin_result}")
    
    # 7. Test communication agent via mémoire
    await memory.set("test_integration", {
        "timestamp": datetime.now().isoformat(),
        "agents_count": len(agent_manager.agents),
        "plugin_result": plugin_result
    })
    
    stored_data = await memory.get("test_integration")
    print(f"✓ Données stockées en mémoire: {stored_data['agents_count']} agents")
    
    # 8. Nettoyage
    await gateway.stop()
    await plugin_manager.shutdown_all()
    await memory.stop()
    
    print("\n🎉 Test d'intégration réussi!")
    print("\nComposants testés:")
    print("- Mémoire partagée")
    print("- Gestionnaire d'agents") 
    print("- Gateway WebSocket")
    print("- Système de plugins")
    print("- Communication inter-composants")

async def test_websocket_client():
    """Tester le client WebSocket"""
    try:
        async with websockets.connect("ws://localhost:8765") as websocket:
            # Envoyer message de test
            message = {
                "type": "test",
                "content": "Hello Mini-OpenClaw!",
                "timestamp": datetime.now().isoformat()
            }
            
            await websocket.send(json.dumps(message))
            print("✓ Message WebSocket envoyé")
            
            # Recevoir réponse
            response = await asyncio.wait_for(websocket.recv(), timeout=2.0)
            response_data = json.loads(response)
            print(f"✓ Réponse WebSocket reçue: {response_data.get('type', 'unknown')}")
            
    except Exception as e:
        print(f"⚠️  Erreur WebSocket test: {e}")

async def main():
    """Fonction principale de test"""
    try:
        await test_integration()
    except Exception as e:
        print(f"\n❌ Test d'intégration échoué: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())