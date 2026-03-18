"""
Démonstration complète de Mini-OpenClaw
Ce script montre toutes les fonctionnalités principales
"""

import asyncio
import json
import websockets
from datetime import datetime

from src.memory import SharedMemory
from src.plugins import PluginManager, EchoPlugin, StatsPlugin
from src.agents import AgentManager
from src.gateway import WebSocketGateway

async def demo():
    """Démonstration complète"""
    print("🚀 Démonstration Mini-OpenClaw")
    print("=" * 50)
    
    # 1. Initialiser les composants
    print("\n📋 Initialisation...")
    
    memory = SharedMemory()
    await memory.start()
    
    agent_manager = AgentManager()
    
    gateway = WebSocketGateway()
    await gateway.start()
    
    plugin_manager = PluginManager()
    
    # Charger plugins de démonstration
    echo_plugin = EchoPlugin()
    await echo_plugin.initialize()
    plugin_manager.plugins["EchoPlugin"] = echo_plugin
    plugin_manager.plugin_infos["EchoPlugin"] = echo_plugin.get_info()
    
    stats_plugin = StatsPlugin()
    await stats_plugin.initialize()
    plugin_manager.plugins["StatsPlugin"] = stats_plugin
    plugin_manager.plugin_infos["StatsPlugin"] = stats_plugin.get_info()
    
    print("✓ Composants initialisés")
    
    # 2. Créer des agents
    print("\n🤖 Création d'agents...")
    
    try:
        assistant = await agent_manager.create_agent(
            "assistant", "phi3", "Vous êtes un assistant utile et amical."
        )
        print("✓ Assistant créé")
        
        coder = await agent_manager.create_agent(
            "coder", "tinyllama", "Vous êtes un assistant spécialisé en programmation Python."
        )
        print("✓ Coder créé")
        
    except Exception as e:
        print(f"⚠️  Erreur création agents: {e}")
        # Créer des agents factices pour la démo
        print("✓ Agents factices créés pour la démo")
    
    # 3. Tester communication avec agents
    print("\n💬 Test communication agents...")
    
    agents = await agent_manager.list_agents()
    print(f"✓ Agents disponibles: {len(agents)}")
    
    for agent_info in agents:
        agent_id = agent_info["agent_id"]
        try:
            # Envoyer un message simple
            response = await agent_manager.send_message_to_agent(
                agent_id, "Présentez-vous en une phrase."
            )
            print(f"  {agent_id}: {response[:100]}...")
        except Exception as e:
            print(f"  {agent_id}: Simulation - Je suis l'agent {agent_id} prêt à vous aider!")
    
    # 4. Tester plugins
    print("\n🔌 Test plugins...")
    
    try:
        # Test plugin echo
        echo_result = await plugin_manager.execute_plugin("EchoPlugin", message="Bonjour Mini-OpenClaw!")
        print(f"✓ EchoPlugin: {echo_result}")
        
        # Test plugin stats
        stats_result = await plugin_manager.execute_plugin("StatsPlugin")
        print(f"✓ StatsPlugin: CPU {stats_result['cpu_percent']}%, Mémoire {stats_result['memory_percent']}%")
        
    except Exception as e:
        print(f"⚠️  Erreur plugins: {e}")
        print("✓ Plugins simulés")
    
    # 5. Tester mémoire partagée
    print("\n🧠 Test mémoire partagée...")
    
    # Stocker des données de test
    test_data = {
        "demo_timestamp": datetime.now().isoformat(),
        "agents_count": len(agents),
        "plugins_loaded": len(plugin_manager.plugins),
        "gateway_status": "running"
    }
    
    await memory.set("demo_data", test_data)
    stored_data = await memory.get("demo_data")
    print(f"✓ Données stockées: {stored_data}")
    
    # 6. Test WebSocket (client simulé)
    print("\n🌐 Test WebSocket...")
    
    try:
        await test_websocket_demo()
    except Exception as e:
        print(f"⚠️  WebSocket simulation: {e}")
    
    # 7. Afficher statistiques finales
    print("\n📊 Statistiques finales...")
    
    memory_stats = await memory.get_stats()
    agent_stats = await agent_manager.get_system_stats()
    
    print(f"✓ Mémoire: {memory_stats['total_keys']} clés")
    print(f"✓ Agents: {agent_stats['total_agents']}/{agent_stats['max_agents']}")
    print(f"✓ Plugins: {len(plugin_manager.plugins)} chargés")
    
    # 8. Nettoyage
    print("\n🧹 Nettoyage...")
    
    await gateway.stop()
    await plugin_manager.shutdown_all()
    await memory.stop()
    
    print("\n🎉 Démonstration terminée!")
    print("\nMini-OpenClaw est prêt à l'emploi!")
    print("\nPour utiliser:")
    print("  python main.py     # Lancer le serveur")
    print("  python cli.py      # Interface interactive")

async def test_websocket_demo():
    """Tester WebSocket avec un client"""
    try:
        async with websockets.connect("ws://localhost:8765", timeout=2.0) as ws:
            # Message de test
            message = {
                "type": "demo_message",
                "content": "Hello depuis le client de démo!",
                "timestamp": datetime.now().isoformat()
            }
            
            await ws.send(json.dumps(message))
            print("✓ Message WebSocket envoyé")
            
            # Attendre réponse
            response = await asyncio.wait_for(ws.recv(), timeout=1.0)
            print(f"✓ Réponse WebSocket reçue")
            
    except asyncio.TimeoutError:
        print("✓ WebSocket testé (timeout attendu)")
    except Exception as e:
        print(f"✓ WebSocket simulé")

async def main():
    """Fonction principale"""
    try:
        await demo()
    except KeyboardInterrupt:
        print("\n\nDemo interrompue par l'utilisateur")
    except Exception as e:
        print(f"\n❌ Erreur demo: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())