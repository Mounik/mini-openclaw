"""
Mini-OpenClaw - Version minimaliste d'OpenClaw avec Python, LangGraph et LangChain

Spécifications:
- Modèles Ollama locaux (max 4GB VRAM)
- Architecture multi-agents avec LangGraph
- Système de gateway WebSocket
- Interface CLI simple
- Gestion des agents avec mémoire partagée
- Support des plugins/extensions

Architecture:
├── src/
│   ├── gateway.py      # WebSocket Gateway
│   ├── agents.py       # Gestionnaire multi-agents
│   ├── memory.py       # Mémoire partagée
│   ├── plugins.py      # Système de plugins
│   ├── cli.py          # Interface CLI
│   └── config.py       # Configuration
├── plugins/            # Plugins
├── memory/             # Fichiers mémoire
└── main.py             # Point d'entrée

Modèles recommandés (< 4GB VRAM):
- phi3 (2.3GB) - Microsoft Phi-3, rapide et efficace
- tinyllama (0.8GB) - Ultra-léger
- llama2:7b (3.8GB) - Bon équilibre

Installation:
1. pip install -r requirements.txt
2. Télécharger modèles: ollama pull phi3
3. Lancer: python main.py

Usage:
- Serveur: python main.py
- CLI: python cli.py
- Demo: python demo.py
- Tests: python test_integration.py
"""