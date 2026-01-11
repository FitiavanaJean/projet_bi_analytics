"""
Module d'extraction des données sources
"""
import pandas as pd
import logging
import sys
from pathlib import Path

# Ajouter le chemin parent pour les imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from Config.config import SOURCE_FILES, CSV_SEPARATOR, CSV_ENCODING

logger = logging.getLogger(__name__)


class DataExtractor:
    """Classe pour extraire les données des fichiers CSV sources"""
    
    def __init__(self):
        self.data = {}
    
    def extract_all(self) -> dict:
        """
        Extrait toutes les données sources
        
        Returns:
            dict: Dictionnaire contenant tous les DataFrames
        """
        logger.info("========== EXTRACTION DES DONNÉES ==========")
        
        for name, filepath in SOURCE_FILES.items():
            self.data[name] = self._extract_file(name, filepath)
        
        logger.info("✓ Extraction terminée")
        return self.data
    
    def _extract_file(self, name: str, filepath: Path) -> pd.DataFrame:
        """
        Extrait un fichier CSV
        
        Args:
            name: Nom du fichier
            filepath: Chemin du fichier
            
        Returns:
            DataFrame contenant les données
        """
        try:
            df = pd.read_csv(filepath, sep=CSV_SEPARATOR, encoding=CSV_ENCODING)
            logger.info(f"✓ {name}.csv : {len(df)} lignes chargées")
            return df
        except FileNotFoundError:
            logger.error(f"✗ Fichier non trouvé : {filepath}")
            raise
        except Exception as e:
            logger.error(f"✗ Erreur lors du chargement de {name}.csv : {e}")
            raise
    
    def get_data(self, name: str) -> pd.DataFrame:
        """Retourne les données d'un fichier spécifique"""
        return self.data.get(name)
