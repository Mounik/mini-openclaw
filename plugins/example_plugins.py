"""
Plugin exemple pour Mini-OpenClaw
Ce plugin démontre comment créer un plugin personnalisé
"""

import asyncio
import logging
import sys
from datetime import datetime
from pathlib import Path

# Ajouter le répertoire parent au PYTHONPATH
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.plugins import BasePlugin

logger = logging.getLogger(__name__)

class WeatherPlugin(BasePlugin):
    """Plugin météo simple"""
    
    def __init__(self):
        super().__init__()
        self.name = "WeatherPlugin"
        self.version = "1.0.0"
        self.description = "Plugin météo simple avec données simulées"
        self.author = "Mini-OpenClaw"
    
    async def initialize(self) -> bool:
        """Initialiser le plugin"""
        logger.info("WeatherPlugin initialisé")
        return True
    
    async def execute(self, city: str = "Paris", **kwargs) -> dict:
        """Obtenir la météo pour une ville"""
        # Données météo simulées
        weather_data = {
            "Paris": {"temp": 18, "condition": "nuageux", "humidity": 65},
            "Lille": {"temp": 16, "condition": "pluie légère", "humidity": 80},
            "Lyon": {"temp": 20, "condition": "ensoleillé", "humidity": 55},
            "Marseille": {"temp": 22, "condition": "ensoleillé", "humidity": 45},
        }
        
        # Obtenir les données pour la ville demandée
        data = weather_data.get(city, {
            "temp": 15,
            "condition": "partiellement nuageux",
            "humidity": 60
        })
        
        return {
            "city": city,
            "temperature": data["temp"],
            "condition": data["condition"],
            "humidity": data["humidity"],
            "timestamp": datetime.now().isoformat(),
            "unit": "celsius"
        }
    
    async def shutdown(self):
        """Arrêter le plugin"""
        logger.info("WeatherPlugin arrêté")

class CalculatorPlugin(BasePlugin):
    """Plugin calculatrice"""
    
    def __init__(self):
        super().__init__()
        self.name = "CalculatorPlugin"
        self.version = "1.0.0"
        self.description = "Plugin calculatrice pour opérations mathématiques"
        self.author = "Mini-OpenClaw"
    
    async def initialize(self) -> bool:
        logger.info("CalculatorPlugin initialisé")
        return True
    
    async def execute(self, operation: str = "help", a: float = 0, b: float = 0, **kwargs) -> dict:
        """Effectuer une opération mathématique"""
        operations = {
            "add": a + b,
            "subtract": a - b,
            "multiply": a * b,
            "divide": a / b if b != 0 else "error: division by zero",
            "power": a ** b,
            "sqrt": a ** 0.5 if a >= 0 else "error: negative number",
        }
        
        if operation == "help":
            return {
                "available_operations": list(operations.keys()),
                "usage": "operation: str, a: float, b: float (optional)"
            }
        
        result = operations.get(operation, f"error: unknown operation '{operation}'")
        
        return {
            "operation": operation,
            "operands": {"a": a, "b": b},
            "result": result,
            "timestamp": datetime.now().isoformat()
        }
    
    async def shutdown(self):
        logger.info("CalculatorPlugin arrêté")