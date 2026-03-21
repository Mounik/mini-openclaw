# Changelog

## [1.0.1] - 2026-03-21

### Fixed
- Ajout de la dépendance manquante `langchain-ollama` dans `requirements.txt`
- Chargement automatique des variables d'environnement depuis `.env` dans `main.py`
- Meilleure gestion des imports optionnels dans `agents.py` pour éviter les crashes
- Création du fichier `.env` par défaut à partir de `.env.example`

### Changed
- Imports conditionnels pour LangGraph et ChatOllama (compatibilité améliorée)
- Messages d'avertissement si certaines dépendances sont manquantes

## [1.0.0] - 2026-03-18

### Added
- Version initiale de Mini-OpenClaw
- Système multi-agents avec LangGraph
- Gateway WebSocket
- Mémoire partagée
- Système de plugins
- Interface CLI avec Rich
- Support modèles Ollama (phi3, tinyllama, etc.)
