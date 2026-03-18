# 🎯 Mini-OpenClaw

**Version ultra-légère d'OpenClaw avec Python, LangGraph et LangChain**

> Une alternative minimaliste mais puissante, optimisée pour machines modestes (16GB RAM / 8GB VRAM)

---

## 🚀 Caractéristiques

### **Multi-Agents Intelligents**
- 🧠 **LangGraph** pour orchestration multi-agents
- 🤖 **Modèles Ollama locaux** (phi3, tinyllama)
- 💬 **Chat interactif** avec agents
- 🔄 **Mémoire partagée** entre agents

### **Infrastructure Légère**
- ⚡ **WebSocket Gateway** simplifié
- 🔌 **Système de plugins** extensible
- 📊 **Monitoring en temps réel**
- 🎮 **Interface CLI riche** (Rich)

### **Optimisations Hardware**
- 📏 **< 4GB VRAM** (modèles ultra-légers)
- 🎯 **< 8GB RAM** usage système
- ⚙️ **Python 3.11+** avec async/await
- 🗂️ **Stockage local** (JSON/memory)

---

## 📦 Installation

### **Prérequis**
```bash
# Python 3.11+
python --version

# Ollama (modèles locaux)
curl -fsSL https://ollama.com/install.sh | sh
```

### **Installation rapide**
```bash
git clone <repo>
cd mini-openclaw
python install.py
```

### **Installation manuelle**
```bash
# Dépendances
pip install -r requirements.txt

# Modèles Ollama
ollama pull phi3      # ~2.3GB, très performant
ollama pull tinyllama # ~0.8GB, ultra-léger
```

---

## 🎯 Démarrage rapide

### **Lancer le serveur**
```bash
python main.py
# Gateway WebSocket: ws://localhost:8765
```

### **Interface CLI**
```bash
python cli.py
# Menu interactif avec Rich
```

### **Tests**
```bash
python -m tests.test_core
# Vérifier l'installation
```

---

## 🧠 Utilisation

### **Créer un agent**
```python
from src.agents import AgentManager

manager = AgentManager()
agent = await manager.create_agent(
    agent_id="assistant",
    model_name="phi3",
    system_prompt="Vous êtes un assistant utile."
)
```

### **Envoyer un message**
```python
response = await manager.send_message_to_agent(
    "assistant", 
    "Bonjour! Comment vas-tu?"
)
print(response)
```

### **Créer un plugin**
```python
from src.plugins import BasePlugin

class MonPlugin(BasePlugin):
    async def execute(self, message: str) -> str:
        return f"Traité: {message}"
```

---

## 📁 Architecture

```
mini-openclaw/
├── 🎯 main.py                 # Serveur principal
├── 🖥️ cli.py                  # Interface CLI
├── 📦 install.py              # Installation
├── 🧠 src/
│   ├── agents.py              # Gestionnaire multi-agents
│   ├── gateway.py             # WebSocket Gateway
│   ├── plugins.py             # Système de plugins
│   ├── memory.py              # Mémoire partagée
│   └── config.py              # Configuration
├── 🔌 plugins/                # Plugins personnalisés
└── 🧪 tests/                  # Tests unitaires
```

---

## 🔧 Configuration

### **Modèles disponibles**
```python
# src/config.py
LIGHTWEIGHT_MODELS = {
    "phi3": {"size": "2.3GB", "performance": "excellente"},
    "tinyllama": {"size": "0.8GB", "performance": "bonne"},
    "llama2:7b": {"size": "3.8GB", "performance": "très bonne"},
}
```

### **Limites système**
```python
MAX_AGENTS = 10          # Nombre max d'agents
AGENT_TIMEOUT = 30       # Timeout en secondes
DEFAULT_MODEL = "phi3"   # Modèle par défaut
```

---

## 🎮 Interface CLI

### **Menu principal**
```
1. 📊 Statut du système
2. 🤖 Créer un agent
3. 💬 Chat avec un agent
4. 🔌 Exécuter un plugin
5. 🧠 Mémoire partagée
6. ❌ Quitter
```

### **Chat interactif**
```
💬 Chat avec assistant
Vous: Bonjour!
assistant: Bonjour! Comment puis-je vous aider?
```

---

## 🔌 Plugins

### **Plugins inclus**
- **EchoPlugin**: Test de base
- **StatsPlugin**: Statistiques système
- **WeatherPlugin**: Météo simulée
- **CalculatorPlugin**: Calculs mathématiques

### **Créer un plugin**
```python
from src.plugins import BasePlugin

class MonPlugin(BasePlugin):
    async def initialize(self) -> bool:
        return True
    
    async def execute(self, **kwargs) -> Any:
        return "Résultat du plugin"
```

---

## 📊 Performance

### **Consommation mémoire**
- **phi3**: ~2.3GB VRAM
- **tinyllama**: ~0.8GB VRAM
- **Système**: ~2GB RAM
- **Total**: < 8GB VRAM / < 16GB RAM

### **Benchmarks**
- **Temps de réponse**: < 2 secondes
- **Agents simultanés**: Jusqu'à 10 agents
- **Plugins**: Chargement dynamique

---

## 🧪 Tests

```bash
# Tests unitaires
python -m tests.test_core

# Test performance
python tests/benchmark.py

# Test mémoire
python tests/memory_test.py
```

---

## 🤝 Contribution

1. **Fork** le projet
2. **Créer** une branche (`git checkout -b feature/amazing`)
3. **Commit** vos changements (`git commit -m 'Add amazing feature'`)
4. **Push** vers la branche (`git push origin feature/amazing`)
5. **Ouvrir** une Pull Request

---

## 📄 Licence

**MIT License** - Voir fichier `LICENSE` pour détails

---

## 🆘 Support

- **Documentation**: `/docs/`
- **Issues**: GitHub Issues
- **Discord**: Communauté OpenClaw

---

## ⚡ Comparaison avec OpenClaw

| Fonctionnalité | OpenClaw | Mini-OpenClaw |
|----------------|----------|---------------|
| **Multi-agents** | ✅ | ✅ |
| **WebSocket Gateway** | ✅ | ✅ |
| **Plugins** | ✅ | ✅ |
| **Interface Web** | ✅ | ❌ (CLI uniquement) |
| **Mémoire requise** | 32GB+ | 16GB |
| **VRAM requise** | 16GB+ | 8GB |
| **Poids installation** | ~500MB | ~50MB |
| **Complexité** | Élevée | Moyenne |

---

## 🎯 Roadmap

- [ ] **Interface Web** (React lite)
- [ ] **Plus de modèles** Ollama
- [ ] **Authentification** avancée
- [ ] **Clustering** multi-machines
- [ ] **API REST** complète

---

**Mini-OpenClaw** - *"Big features, small footprint!"* 🚀

*Développé avec ❤️ pour les machines modestes*