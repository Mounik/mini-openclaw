# Mini-OpenClaw - Guide de démarrage rapide

## 🚀 Installation en 5 minutes

### 1. Prérequis
- Python 3.11+
- Ollama installé
- 16GB RAM / 8GB VRAM max

### 2. Installation
```bash
# Télécharger Mini-OpenClaw
git clone <repository>
cd mini-openclaw

# Installer les dépendances
pip3 install -r requirements.txt --user

# Installer Ollama (si nécessaire)
curl -fsSL https://ollama.com/install.sh | sh
```

### 3. Télécharger un modèle
```bash
# Modèle léger recommandé (2.3GB VRAM)
ollama pull phi3

# Ou modèle ultra-léger (0.8GB VRAM)
ollama pull tinyllama
```

### 4. Lancer le système
```bash
# Démarrer le serveur
python3 main.py

# Dans un autre terminal, lancer l'interface CLI
python3 cli.py
```

## 🎯 Usage rapide

### Interface CLI
```bash
python3 cli.py
```

Menu principal:
- **1** - Statut du système
- **2** - Créer un agent
- **3** - Chat avec un agent
- **4** - Exécuter un plugin
- **5** - Gérer la mémoire
- **6** - Quitter

### Exemples d'utilisation

#### Créer un agent
```bash
# Dans le CLI, choisir option 2
ID de l'agent: mon_assistant
Choisir le modèle: 1 (phi3)
Prompt système: Vous êtes un assistant utile
```

#### Chat avec un agent
```bash
# Dans le CLI, choisir option 3
Choisir l'agent: 1 (mon_assistant)
Vous: Bonjour! Qu'est-ce que tu peux faire?
```

#### Utiliser la mémoire
```bash
# Dans le CLI, option 5
Mémoire partagée > Écrire une valeur
Clé: projet_info
Valeur: {"nom": "Mon Projet", "version": "1.0"}
```

## 🔧 Configuration

Modifier `.env` pour:
- Changer le modèle par défaut: `DEFAULT_MODEL=phi3`
- Modifier le port WebSocket: `WS_PORT=8765`
- Ajuster les limites: `MAX_AGENTS=10`

## 📊 Performance attendue

| Configuration | RAM utilisée | VRAM utilisée | Performance |
|---------------|--------------|---------------|-------------|
| tinyllama     | ~2GB         | ~0.8GB        | Rapide      |
| phi3          | ~4GB         | ~2.3GB        | Bonne       |
| llama2:7b     | ~6GB         | ~3.8GB        | Excellente  |

## 🛠️ Commandes utiles

### Ollama
```bash
# Lister modèles installés
ollama list

# Télécharger un modèle
ollama pull phi3

# Tester un modèle
ollama run phi3
```

### Mini-OpenClaw
```bash
# Tests rapides
python3 -c "from src.memory import SharedMemory; import asyncio; async def t(): m=SharedMemory(); await m.start(); await m.set('test','ok'); print(await m.get('test')); await m.stop(); asyncio.run(t())"

# Vérifier installation
python3 demo.py
```

## 🔍 Dépannage

### Erreur "model not found"
- Télécharger le modèle: `ollama pull phi3`
- Vérifier qu'Ollama fonctionne: `ollama list`

### Port 8765 déjà utilisé
- Modifier `.env`: `WS_PORT=8766`
- Redémarrer le serveur

### Problème de mémoire
- Réduire `MAX_AGENTS` dans `.env`
- Utiliser `tinyllama` au lieu de `phi3`

### Erreurs Python
- Vérifier Python 3.11+: `python3 --version`
- Réinstaller dépendances: `pip3 install -r requirements.txt --user`

## 🚀 Prochaines étapes

1. **Explorer les plugins**: Modifier `plugins/example_plugins.py`
2. **Créer des agents personnalisés**: Utiliser la CLI ou API
3. **Étendre la mémoire**: Implémenter des backends
4. **Ajouter des modèles**: Télécharger via Ollama
5. **Personnaliser l'interface**: Modifier `src/cli.py`

## 📚 Ressources

- [Documentation Ollama](https://ollama.ai/docs)
- [LangGraph Documentation](https://python.langchain.com/docs/langgraph)
- [Mini-OpenClaw README](README.md)

## 💡 Tips

- **Débuter**: Commencez avec `tinyllama` pour tester
- **Performance**: `phi3` est le meilleur compromis
- **Mémoire**: Activez la sauvegarde auto dans la config
- **Plugins**: Inspirez-vous des exemples fournis
- **Debug**: Utilisez `python3 demo.py` pour vérifier l'installation