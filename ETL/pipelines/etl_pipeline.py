"""
Pipeline ETL principal
"""
import logging
import sys
from pathlib import Path
from datetime import datetime

# Ajouter le chemin parent pour les imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from Config.config import LOGS_DIR
from ETL.extract.extractors import DataExtractor
from ETL.extract.validators import DataValidator, ETLValidationError
from ETL.transform.transformers import DataTransformer
from ETL.load.loaders import DataLoader


def setup_logging() -> logging.Logger:
    """Configure le système de logging"""
    # Créer le dossier de logs
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    
    # Nom du fichier de log avec timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    log_file = LOGS_DIR / f"etl_{timestamp}.log"
    
    # Configuration du logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-7s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info(f"Fichier de log : {log_file}")
    
    return logger


def run_etl():
    """Exécute le pipeline ETL complet"""
    logger = setup_logging()
    
    logger.info("=" * 60)
    logger.info("           DÉMARRAGE DU PIPELINE ETL")
    logger.info("=" * 60)
    
    start_time = datetime.now()
    
    try:
        # =====================================================================
        # ÉTAPE 1 : EXTRACTION
        # =====================================================================
        extractor = DataExtractor()
        source_data = extractor.extract_all()
        
        # =====================================================================
        # ÉTAPE 2 : VALIDATION
        # =====================================================================
        validator = DataValidator()
        validator.validate_all(source_data)
        
        # =====================================================================
        # ÉTAPE 3 : TRANSFORMATION
        # =====================================================================
        transformer = DataTransformer(source_data)
        transformed_data = transformer.transform_all()
        
        # =====================================================================
        # ÉTAPE 4 : CHARGEMENT
        # =====================================================================
        loader = DataLoader(transformed_data)
        output_dir = loader.load_all()
        
        # =====================================================================
        # RÉSUMÉ
        # =====================================================================
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        logger.info("=" * 60)
        logger.info("           ETL TERMINÉ AVEC SUCCÈS")
        logger.info("=" * 60)
        logger.info(f"Durée totale : {duration:.2f} secondes")
        logger.info(f"Fichiers CSV : {output_dir}")
        logger.info("=" * 60)
        
        # Afficher les statistiques
        logger.info("STATISTIQUES :")
        for table_name, df in transformed_data.items():
            logger.info(f"  - {table_name} : {len(df)} lignes")
        
        return True
        
    except ETLValidationError as e:
        logger.error("=" * 60)
        logger.error("           ETL ARRÊTÉ - ERREUR DE VALIDATION")
        logger.error("=" * 60)
        logger.error(f"Erreur : {e}")
        return False
        
    except Exception as e:
        logger.error("=" * 60)
        logger.error("           ETL ARRÊTÉ - ERREUR INATTENDUE")
        logger.error("=" * 60)
        logger.error(f"Erreur : {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False


if __name__ == "__main__":
    success = run_etl()
    sys.exit(0 if success else 1)
