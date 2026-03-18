"""
Configuration et constantes du système
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Charger le fichier .env
load_dotenv()

# Chemins
BASE_DIR = Path(__file__).parent.parent
PLUGINS_DIR = BASE_DIR / "plugins"
MEMORY_DIR = BASE_DIR / "memory"
LOGS_DIR = BASE_DIR / "logs"

# Configuration Ollama
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "phi3")
MAX_MODEL_SIZE = os.getenv("MAX_MODEL_SIZE", "4GB")

# Configuration WebSocket
WS_HOST = os.getenv("WS_HOST", "localhost")
WS_PORT = int(os.getenv("WS_PORT", "8765"))
MAX_CONNECTIONS = int(os.getenv("MAX_CONNECTIONS", "100"))

# Configuration mémoire
MEMORY_TYPE = os.getenv("MEMORY_TYPE", "shared")
MEMORY_FILE = MEMORY_DIR / "shared_memory.json"
MAX_MEMORY_SIZE = os.getenv("MAX_MEMORY_SIZE", "1GB")

# Configuration agents
MAX_AGENTS = int(os.getenv("MAX_AGENTS", "10"))
AGENT_TIMEOUT = int(os.getenv("AGENT_TIMEOUT", "30"))
ENABLE_MULTI_AGENTS = os.getenv("ENABLE_MULTI_AGENTS", "true").lower() == "true"

# Configuration plugins
AUTOLOAD_PLUGINS = os.getenv("AUTOLOAD_PLUGINS", "true").lower() == "true"

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = LOGS_DIR / "mini-openclaw.log"

# Modèles Ollama recommandés pour 4GB max VRAM
LIGHTWEIGHT_MODELS = {
    "phi3": {
        "name": "phi3",
        "size": "2.3GB",
        "params": "3.8B",
        "description": "Microsoft Phi-3, rapide et efficace"
    },
    "tinyllama": {
        "name": "tinyllama",
        "size": "0.8GB", 
        "params": "1.1B",
        "description": "TinyLlama, ultra-léger"
    },
    "llama2:7b": {
        "name": "llama2:7b",
        "size": "3.8GB",
        "params": "7B",
        "description": "Llama 2 7B, bon équilibre"
    },
    "mistral:7b": {
        "name": "mistral:7b", 
        "size": "4.1GB",
        "params": "7B",
        "description": "Mistral 7B, performant"
    }
}