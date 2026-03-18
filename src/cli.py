"""
Interface CLI pour Mini-OpenClaw
"""

import asyncio
import logging
import sys
from typing import Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.text import Text
from rich import print as rprint
import click

from .config import DEFAULT_MODEL, LIGHTWEIGHT_MODELS
from .agents import AgentManager
from .gateway import WebSocketGateway
from .plugins import PluginManager
from .memory import SharedMemory

console = Console()

class MiniOpenClawCLI:
    """Interface CLI principale"""
    
    def __init__(self):
        self.agent_manager: Optional[AgentManager] = None
        self.gateway: Optional[WebSocketGateway] = None
        self.plugin_manager: Optional[PluginManager] = None
        self.memory: Optional[SharedMemory] = None
        self.running = False
        
    async def start_services(self):
        """Démarrer les services"""
        console.print("[bold blue]Démarrage Mini-OpenClaw...[/bold blue]")
        
        # Mémoire partagée
        self.memory = SharedMemory()
        await self.memory.start()
        console.print("[green]✓ Mémoire partagée démarrée[/green]")
        
        # Gestionnaire d'agents
        self.agent_manager = AgentManager()
        console.print("[green]✓ Gestionnaire d'agents prêt[/green]")
        
        # Gateway WebSocket
        self.gateway = WebSocketGateway()
        await self.gateway.start()
        console.print(f"[green]✓ Gateway WebSocket démarré sur ws://localhost:8765[/green]")
        
        # Gestionnaire de plugins
        self.plugin_manager = PluginManager()
        plugins_loaded = await self.plugin_manager.load_plugins_from_directory()
        console.print(f"[green]✓ {plugins_loaded} plugins chargés[/green]")
        
        console.print("[bold green]Mini-OpenClaw prêt![/bold green]")
    
    async def stop_services(self):
        """Arrêter les services"""
        console.print("[yellow]Arrêt des services...[/yellow]")
        
        if self.gateway:
            await self.gateway.stop()
        if self.memory:
            await self.memory.stop()
        if self.plugin_manager:
            await self.plugin_manager.shutdown_all()
        
        console.print("[red]Services arrêtés[/red]")
    
    async def show_status(self):
        """Afficher le statut du système"""
        if not self.agent_manager or not self.memory:
            console.print("[red]Services non démarrés[/red]")
            return
        
        # Statistiques système
        stats = await self.agent_manager.get_system_stats()
        
        table = Table(title="Statut Mini-OpenClaw")
        table.add_column("Composant", style="cyan")
        table.add_column("Statut", style="green")
        table.add_column("Détails", style="white")
        
        table.add_row("Agents actifs", str(stats["total_agents"]), f"Max: {stats['max_agents']}")
        table.add_row("Mémoire", str(stats["memory_stats"]["total_keys"]), "clés stockées")
        
        if self.plugin_manager:
            plugins = await self.plugin_manager.list_plugins()
            table.add_row("Plugins", str(len(plugins)), "chargés")
        
        console.print(table)
        
        # Liste des agents
        if stats["total_agents"] > 0:
            agents_table = Table(title="Agents actifs")
            agents_table.add_column("ID", style="cyan")
            agents_table.add_column("Modèle", style="yellow")
            agents_table.add_column("Statut", style="green")
            agents_table.add_column("Messages", style="white")
            
            agents = await self.agent_manager.list_agents()
            for agent in agents:
                agents_table.add_row(
                    agent["agent_id"],
                    agent["model"],
                    agent["status"],
                    str(agent["message_count"])
                )
            
            console.print(agents_table)
    
    async def create_agent_interactive(self):
        """Créer un agent en mode interactif"""
        console.print("\n[bold blue]Création d'un nouvel agent[/bold blue]")
        
        # ID de l'agent
        agent_id = Prompt.ask("ID de l'agent", default="assistant")
        
        # Choisir le modèle
        console.print("\nModèles disponibles:")
        for i, (model_key, model_info) in enumerate(LIGHTWEIGHT_MODELS.items(), 1):
            console.print(f"{i}. {model_info['name']} - {model_info['description']} ({model_info['size']})")
        
        model_choice = Prompt.ask("Choisir le modèle", default="1")
        try:
            model_index = int(model_choice) - 1
            model_name = list(LIGHTWEIGHT_MODELS.keys())[model_index]
        except (ValueError, IndexError):
            model_name = DEFAULT_MODEL
        
        # Prompt système
        system_prompt = Prompt.ask("Prompt système (optionnel)", default="")
        
        try:
            agent = await self.agent_manager.create_agent(
                agent_id=agent_id,
                model_name=model_name,
                system_prompt=system_prompt if system_prompt else None
            )
            console.print(f"[green]✓ Agent créé: {agent_id} (modèle: {model_name})[/green]")
            return agent
            
        except Exception as e:
            console.print(f"[red]Erreur création agent: {e}[/red]")
            return None
    
    async def chat_with_agent(self):
        """Chat avec un agent"""
        agents = await self.agent_manager.list_agents()
        
        if not agents:
            console.print("[red]Aucun agent disponible[/red]")
            return
        
        # Choisir l'agent
        console.print("\n[bold blue]Agents disponibles:[/bold blue]")
        for i, agent in enumerate(agents, 1):
            console.print(f"{i}. {agent['agent_id']} ({agent['model']}) - {agent['status']}")
        
        choice = Prompt.ask("Choisir l'agent", default="1")
        try:
            agent_index = int(choice) - 1
            agent_id = agents[agent_index]['agent_id']
        except (ValueError, IndexError):
            console.print("[red]Choix invalide[/red]")
            return
        
        # Chat
        console.print(f"\n[bold green]Chat avec {agent_id}[/bold green]")
        console.print("Tapez 'quit' pour quitter")
        
        while True:
            user_input = Prompt.ask("Vous")
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                break
            
            try:
                # Envoyer message à l'agent
                response = await self.agent_manager.send_message_to_agent(
                    agent_id, user_input
                )
                
                # Afficher la réponse
                console.print(Panel(response, title=f"{agent_id}", border_style="blue"))
                
            except Exception as e:
                console.print(f"[red]Erreur: {e}[/red]")
    
    async def run_plugin(self):
        """Exécuter un plugin"""
        plugins = await self.plugin_manager.list_plugins()
        
        if not plugins:
            console.print("[red]Aucun plugin disponible[/red]")
            return
        
        # Choisir le plugin
        console.print("\n[bold blue]Plugins disponibles:[/bold blue]")
        for i, plugin in enumerate(plugins, 1):
            status = "✓" if plugin.enabled else "✗"
            console.print(f"{i}. {status} {plugin.name} - {plugin.description}")
        
        choice = Prompt.ask("Choisir le plugin", default="1")
        try:
            plugin_index = int(choice) - 1
            plugin_name = plugins[plugin_index].name
        except (ValueError, IndexError):
            console.print("[red]Choix invalide[/red]")
            return
        
        try:
            # Exécuter le plugin
            result = await self.plugin_manager.execute_plugin(plugin_name)
            
            # Afficher le résultat
            console.print(Panel(str(result), title=f"Résultat: {plugin_name}", border_style="green"))
            
        except Exception as e:
            console.print(f"[red]Erreur plugin: {e}[/red]")
    
    async def main_menu(self):
        """Menu principal"""
        self.running = True
        
        while self.running:
            console.print("\n" + "="*50)
            console.print("[bold blue]Mini-OpenClaw - Menu Principal[/bold blue]")
            console.print("="*50)
            
            console.print("1. [cyan]Statut du système[/cyan]")
            console.print("2. [cyan]Créer un agent[/cyan]")
            console.print("3. [cyan]Chat avec un agent[/cyan]")
            console.print("4. [cyan]Exécuter un plugin[/cyan]")
            console.print("5. [cyan]Mémoire partagée[/cyan]")
            console.print("6. [red]Quitter[/red]")
            
            choice = Prompt.ask("\nChoisir une option", default="1")
            
            try:
                if choice == "1":
                    await self.show_status()
                elif choice == "2":
                    await self.create_agent_interactive()
                elif choice == "3":
                    await self.chat_with_agent()
                elif choice == "4":
                    await self.run_plugin()
                elif choice == "5":
                    await self.memory_menu()
                elif choice == "6":
                    if Confirm.ask("Voulez-vous vraiment quitter?"):
                        self.running = False
                else:
                    console.print("[red]Option invalide[/red]")
                    
            except Exception as e:
                console.print(f"[red]Erreur: {e}[/red]")
    
    async def memory_menu(self):
        """Menu mémoire"""
        while True:
            console.print("\n[bold blue]Mémoire Partagée[/bold blue]")
            
            stats = await self.memory.get_stats()
            console.print(f"Clés: {stats['total_keys']}")
            console.print(f"Fichier: {stats['memory_file']}")
            
            console.print("\n1. [cyan]Lister les clés[/cyan]")
            console.print("2. [cyan]Lire une valeur[/cyan]")
            console.print("3. [cyan]Écrire une valeur[/cyan]")
            console.print("4. [cyan]Supprimer une clé[/cyan]")
            console.print("5. [cyan]Retour[/cyan]")
            
            choice = Prompt.ask("Choisir une option", default="1")
            
            if choice == "1":
                keys = await self.memory.keys()
                if keys:
                    console.print("\n[bold]Clés disponibles:[/bold]")
                    for key in keys:
                        console.print(f"- {key}")
                else:
                    console.print("[yellow]Aucune clé[/yellow]")
                    
            elif choice == "2":
                key = Prompt.ask("Clé à lire")
                value = await self.memory.get(key)
                if value is not None:
                    console.print(Panel(str(value), title=f"Valeur: {key}", border_style="blue"))
                else:
                    console.print(f"[yellow]Clé non trouvée: {key}[/yellow]")
                    
            elif choice == "3":
                key = Prompt.ask("Clé")
                value = Prompt.ask("Valeur")
                await self.memory.set(key, value)
                console.print(f"[green]✓ Valeur stockée[/green]")
                
            elif choice == "4":
                key = Prompt.ask("Clé à supprimer")
                if await self.memory.delete(key):
                    console.print(f"[green]✓ Clé supprimée[/green]")
                else:
                    console.print(f"[yellow]Clé non trouvée[/yellow]")
                    
            elif choice == "5":
                break
            else:
                console.print("[red]Option invalide[/red]")
    
    async def run(self):
        """Lancer l'interface CLI"""
        try:
            # Démarrer les services
            await self.start_services()
            
            # Lancer le menu principal
            await self.main_menu()
            
        except KeyboardInterrupt:
            console.print("\n[yellow]Interruption par l'utilisateur[/yellow]")
        except Exception as e:
            console.print(f"[red]Erreur: {e}[/red]")
        finally:
            # Arrêter les services
            await self.stop_services()


@click.command()
@click.option('--debug', is_flag=True, help='Mode debug')
def main(debug):
    """Mini-OpenClaw - Version minimaliste d'OpenClaw"""
    if debug:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.INFO)
    
    try:
        cli = MiniOpenClawCLI()
        asyncio.run(cli.run())
    except KeyboardInterrupt:
        console.print("\n[yellow]Au revoir![/yellow]")
    except Exception as e:
        console.print(f"[red]Erreur fatale: {e}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main()