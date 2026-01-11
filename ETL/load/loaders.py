"""
Module de chargement des données (CSV et PostgreSQL)
Adapté pour le schéma dwh existant
"""
import pandas as pd
import logging
import sys
from pathlib import Path
from datetime import datetime
from sqlalchemy import create_engine, text

# Ajouter le chemin parent pour les imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from Config.config import DB_CONFIG, OUTPUT_DATA_DIR, CSV_SEPARATOR, CSV_ENCODING

logger = logging.getLogger(__name__)

# Schéma PostgreSQL
DB_SCHEMA = "dwh"


class DataLoader:
    """Classe pour charger les données transformées"""
    
    def __init__(self, transformed_data: dict):
        """
        Args:
            transformed_data: Dictionnaire contenant les DataFrames transformés
        """
        self.data = transformed_data
        self.output_dir = None
        self.db_engine = None
    
    def load_all(self) -> str:
        """
        Charge toutes les données (CSV + PostgreSQL)
        
        Returns:
            str: Chemin du dossier de sortie
        """
        logger.info("========== CHARGEMENT DES DONNÉES ==========")
        
        # 1. Créer le dossier de sortie avec timestamp
        self.output_dir = self._create_output_directory()
        
        # 2. Sauvegarder en CSV
        self._save_to_csv()
        
        # 3. Charger dans PostgreSQL
        self._load_to_postgres()
        
        logger.info("✓ Chargement terminé")
        return str(self.output_dir)
    
    def _create_output_directory(self) -> Path:
        """Crée le dossier de sortie avec timestamp"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = OUTPUT_DATA_DIR / timestamp
        output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Dossier de sortie créé : {output_dir}")
        return output_dir
    
    # =========================================================================
    # EXPORT CSV
    # =========================================================================
    
    def _save_to_csv(self):
        """Sauvegarde toutes les tables en CSV"""
        logger.info("Sauvegarde des fichiers CSV...")
        
        # Ordre de sauvegarde (sous-dimensions d'abord)
        tables_order = [
            "dim_categorie_client",
            "dim_ville",
            "dim_categorie_produit",
            "dim_client",
            "dim_produit",
            "dim_temps",
            "fait_ventes"
        ]
        
        for table_name in tables_order:
            if table_name in self.data:
                filepath = self.output_dir / f"{table_name}.csv"
                self.data[table_name].to_csv(
                    filepath, 
                    sep=CSV_SEPARATOR, 
                    index=False, 
                    encoding=CSV_ENCODING
                )
                logger.info(f"✓ {table_name}.csv : {len(self.data[table_name])} lignes exportées")
    
    # =========================================================================
    # CHARGEMENT POSTGRESQL (Schéma dwh existant)
    # =========================================================================
    
    def _load_to_postgres(self):
        """Charge toutes les tables dans PostgreSQL (schéma dwh)"""
        logger.info(f"Chargement dans PostgreSQL (schéma: {DB_SCHEMA})...")
        
        try:
            # Créer la connexion
            self._connect_to_postgres()
            
            # Vider les tables existantes (TRUNCATE CASCADE)
            self._truncate_tables()
            
            # Charger les données dans l'ordre (respect des FK)
            tables_order = [
                "dim_categorie_client",
                "dim_ville",
                "dim_categorie_produit",
                "dim_client",
                "dim_produit",
                "dim_temps",
                "fait_ventes"
            ]
            
            for table_name in tables_order:
                if table_name in self.data:
                    self._load_table(self.data[table_name], table_name)
            
            logger.info("✓ Chargement PostgreSQL terminé")
            
        except Exception as e:
            logger.error(f"✗ Erreur PostgreSQL : {e}")
            raise
        finally:
            if self.db_engine:
                self.db_engine.dispose()
    
    def _connect_to_postgres(self):
        """Établit la connexion à PostgreSQL"""
        connection_string = (
            f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
            f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
        )
        self.db_engine = create_engine(connection_string)
        logger.info(f"✓ Connecté à PostgreSQL ({DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']})")
    
    def _truncate_tables(self):
        """Vide toutes les tables dans l'ordre inverse (respect des FK)"""
        logger.info("Vidage des tables existantes (TRUNCATE CASCADE)...")
        
        # Ordre inverse pour respecter les FK
        tables_to_truncate = [
            "fait_ventes",
            "dim_client",
            "dim_produit",
            "dim_temps",
            "dim_categorie_client",
            "dim_ville",
            "dim_categorie_produit"
        ]
        
        with self.db_engine.connect() as conn:
            for table_name in tables_to_truncate:
                try:
                    conn.execute(text(f"TRUNCATE TABLE {DB_SCHEMA}.{table_name} CASCADE"))
                    logger.info(f"  ✓ {DB_SCHEMA}.{table_name} vidée")
                except Exception as e:
                    logger.warning(f"  ⚠ Impossible de vider {table_name}: {e}")
            conn.commit()
    
    def _load_table(self, df: pd.DataFrame, table_name: str):
        """
        Charge un DataFrame dans une table PostgreSQL
        
        Args:
            df: DataFrame à charger
            table_name: Nom de la table
        """
        try:
            # Charger dans PostgreSQL avec le schéma dwh
            df.to_sql(
                table_name, 
                self.db_engine, 
                schema=DB_SCHEMA,
                if_exists="append", 
                index=False,
                method="multi"
            )
            logger.info(f"✓ {DB_SCHEMA}.{table_name} : {len(df)} lignes chargées")
            
        except Exception as e:
            logger.error(f"✗ Erreur lors du chargement de {table_name} : {e}")
            raise
