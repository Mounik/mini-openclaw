"""
Script d'installation pour Mini-OpenClaw
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python_version():
    """Vérifier la version Python"""
    if sys.version_info < (3, 11):
        print("❌ Python 3.11+ requis")
        sys.exit(1)
    print(f"✓ Python {sys.version.split()[0]}")

def check_ollama():
    """Vérifier si Ollama est installé"""
    try:
        result = subprocess.run(['ollama', '--version'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✓ Ollama: {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        pass
    
    print("⚠️  Ollama non trouvé")
    print("  Pour installer: curl -fsSL https://ollama.com/install.sh | sh")
    return False

def install_dependencies():
    """Installer les dépendances Python"""
    print("📦 Installation des dépendances...")
    
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True)
        print("✓ Dépendances installées")
        return True
    except subprocess.CalledProcessError:
        print("❌ Erreur installation dépendances")
        return False

def pull_models():
    """Télécharger les modèles Ollama recommandés"""
    print("📥 Téléchargement des modèles...")
    
    models = [
        ("phi3", "Microsoft Phi-3 (3.8B params, ~2.3GB)"),
        ("tinyllama", "TinyLlama (1.1B params, ~0.8GB)")
    ]
    
    for model_name, description in models:
        print(f"  {model_name}: {description}")
        try:
            subprocess.run(['ollama', 'pull', model_name], check=True)
            print(f"  ✓ {model_name} téléchargé")
        except subprocess.CalledProcessError:
            print(f"  ❌ Erreur téléchargement {model_name}")

def create_directories():
    """Créer les répertoires nécessaires"""
    directories = ['logs', 'memory', 'plugins', 'tests']
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✓ Répertoire créé: {directory}")

def create_env_file():
    """Créer le fichier .env si nécessaire"""
    if not Path('.env').exists() and Path('.env.example').exists():
        shutil.copy('.env.example', '.env')
        print("✓ Fichier .env créé")

def main():
    """Installation complète"""
    print("🚀 Installation Mini-OpenClaw")
    print("=" * 40)
    
    # Vérifications
    check_python_version()
    ollama_installed = check_ollama()
    
    # Installation
    if install_dependencies():
        create_directories()
        create_env_file()
        
        print("\n✅ Installation terminée!")
        
        if ollama_installed:
            pull = input("\nTélécharger les modèles maintenant? [O/n]: ").strip().lower()
            if pull != 'n':
                pull_models()
        
        print("\n🎯 Pour démarrer:")
        print("  python main.py     # Lancer le serveur")
        print("  python cli.py      # Interface CLI")
        print("  python -m tests.test_core  # Tests")
        
    else:
        print("\n❌ Installation échouée")
        sys.exit(1)

if __name__ == "__main__":
    main()