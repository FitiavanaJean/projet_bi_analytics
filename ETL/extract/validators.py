"""
Module de validation des données sources
"""
import pandas as pd
import logging
import re
import sys
from pathlib import Path
from datetime import datetime

# Ajouter le chemin parent pour les imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from Config.config import (
    EMAIL_SUFFIX, MIN_YEAR, PRODUCT_CODE_PATTERN, 
    ALLOWED_VALUES, DEFAULT_VALUES
)

logger = logging.getLogger(__name__)


class ETLValidationError(Exception):
    """Exception levée lors d'une erreur de validation critique"""
    pass


class DataValidator:
    """Classe pour valider les données sources"""
    
    def __init__(self):
        self.errors = []
        self.warnings = []
    
    def validate_all(self, data: dict) -> bool:
        """
        Valide toutes les données sources
        
        Args:
            data: Dictionnaire contenant tous les DataFrames
            
        Returns:
            True si validation OK, lève une exception sinon
        """
        logger.info("========== VALIDATION DES DONNÉES ==========")
        
        # Validation de cohérence clients <-> dim_client
        self._validate_clients_coherence(data["clients"], data["dim_client"])
        
        # Validation de cohérence produits <-> dim_produit
        self._validate_produits_coherence(data["produits"], data["dim_produit"])
        
        # Validation des colonnes sources
        self._validate_clients(data["clients"])
        self._validate_dim_client(data["dim_client"])
        self._validate_produits(data["produits"])
        self._validate_dim_produit(data["dim_produit"])
        self._validate_dim_temps(data["dim_temps"])
        self._validate_ventes(data["ventes"], data["dim_client"], data["dim_produit"])
        
        logger.info("✓ Validation terminée avec succès")
        return True
    
    # =========================================================================
    # VALIDATIONS DE COHÉRENCE
    # =========================================================================
    
    def _validate_clients_coherence(self, clients: pd.DataFrame, dim_client: pd.DataFrame):
        """Vérifie la cohérence entre clients.csv et dim_client.csv"""
        logger.info("Validation clients.csv ↔ dim_client.csv...")
        
        # Vérifier que tous les IDs existent dans les deux fichiers
        clients_ids = set(clients["id"])
        dim_client_ids = set(dim_client["id"])
        
        missing_in_dim = clients_ids - dim_client_ids
        missing_in_clients = dim_client_ids - clients_ids
        
        if missing_in_dim:
            raise ETLValidationError(
                f"IDs présents dans clients.csv mais absents de dim_client.csv : {missing_in_dim}"
            )
        
        if missing_in_clients:
            raise ETLValidationError(
                f"IDs présents dans dim_client.csv mais absents de clients.csv : {missing_in_clients}"
            )
        
        # Vérifier que nom et prenom correspondent
        merged = clients.merge(dim_client, on="id", suffixes=("_src", "_dim"))
        
        for _, row in merged.iterrows():
            if str(row["nom_src"]).strip() != str(row["nom_dim"]).strip():
                raise ETLValidationError(
                    f"ID {row['id']} : nom différent (clients: '{row['nom_src']}', dim_client: '{row['nom_dim']}')"
                )
            if str(row["prenom_src"]).strip() != str(row["prenom_dim"]).strip():
                raise ETLValidationError(
                    f"ID {row['id']} : prenom différent (clients: '{row['prenom_src']}', dim_client: '{row['prenom_dim']}')"
                )
        
        logger.info(f"✓ Validation réussie : {len(clients)}/{len(clients)} lignes OK")
    
    def _validate_produits_coherence(self, produits: pd.DataFrame, dim_produit: pd.DataFrame):
        """Vérifie la cohérence entre produits.csv et dim_produit.csv"""
        logger.info("Validation produits.csv ↔ dim_produit.csv...")
        
        # Vérifier que tous les codes existent dans les deux fichiers
        produits_codes = set(produits["code"])
        dim_produit_codes = set(dim_produit["code"])
        
        missing_in_dim = produits_codes - dim_produit_codes
        missing_in_produits = dim_produit_codes - produits_codes
        
        if missing_in_dim:
            raise ETLValidationError(
                f"Codes présents dans produits.csv mais absents de dim_produit.csv : {missing_in_dim}"
            )
        
        if missing_in_produits:
            raise ETLValidationError(
                f"Codes présents dans dim_produit.csv mais absents de produits.csv : {missing_in_produits}"
            )
        
        # Vérifier que designation correspond
        merged = produits.merge(dim_produit, on="code", suffixes=("_src", "_dim"))
        
        for _, row in merged.iterrows():
            if str(row["designation_src"]).strip() != str(row["designation_dim"]).strip():
                raise ETLValidationError(
                    f"Code {row['code']} : designation différente (produits: '{row['designation_src']}', dim_produit: '{row['designation_dim']}')"
                )
        
        logger.info(f"✓ Validation réussie : {len(produits)}/{len(produits)} lignes OK")
    
    # =========================================================================
    # VALIDATIONS PAR FICHIER SOURCE
    # =========================================================================
    
    def _validate_clients(self, df: pd.DataFrame):
        """Valide clients.csv"""
        logger.info("Validation clients.csv...")
        self._validate_id_column(df, "id", "clients.csv")
        self._validate_email_column(df, "email", "clients.csv")
        logger.info("✓ clients.csv validé")
    
    def _validate_dim_client(self, df: pd.DataFrame):
        """Valide dim_client.csv"""
        logger.info("Validation dim_client.csv...")
        self._validate_id_column(df, "id", "dim_client.csv")
        self._validate_email_column(df, "email", "dim_client.csv")
        self._validate_categorie_column(df, "categorie_client", ALLOWED_VALUES["categorie_client"], "dim_client.csv")
        logger.info("✓ dim_client.csv validé")
    
    def _validate_produits(self, df: pd.DataFrame):
        """Valide produits.csv"""
        logger.info("Validation produits.csv...")
        self._validate_code_column(df, "code", "produits.csv")
        self._validate_prix_column(df, "PrixHT", "produits.csv")
        logger.info("✓ produits.csv validé")
    
    def _validate_dim_produit(self, df: pd.DataFrame):
        """Valide dim_produit.csv"""
        logger.info("Validation dim_produit.csv...")
        self._validate_code_column(df, "code", "dim_produit.csv")
        self._validate_prix_column(df, "PrixHT", "dim_produit.csv")
        self._validate_categorie_column(df, "categorie", ALLOWED_VALUES["categorie_produit"], "dim_produit.csv")
        logger.info("✓ dim_produit.csv validé")
    
    def _validate_dim_temps(self, df: pd.DataFrame):
        """Valide dim_temps.csv"""
        logger.info("Validation dim_temps.csv...")
        self._validate_date_column(df, "date", "dim_temps.csv")
        logger.info("✓ dim_temps.csv validé")
    
    def _validate_ventes(self, df: pd.DataFrame, dim_client: pd.DataFrame, dim_produit: pd.DataFrame):
        """Valide ventes.csv"""
        logger.info("Validation ventes.csv...")
        
        # Validation id_vente
        self._validate_id_column(df, "id_vente", "ventes.csv")
        
        # Validation date
        self._validate_date_column(df, "date", "ventes.csv")
        
        # Validation FK client
        valid_clients = set(dim_client["id"])
        invalid_clients = df[~df["client"].isin(valid_clients)]
        if not invalid_clients.empty:
            raise ETLValidationError(
                f"ventes.csv : FK orphelines pour client : {invalid_clients['client'].unique().tolist()}"
            )
        
        # Validation FK produit
        valid_produits = set(dim_produit["code"])
        invalid_produits = df[~df["produit"].isin(valid_produits)]
        if not invalid_produits.empty:
            raise ETLValidationError(
                f"ventes.csv : FK orphelines pour produit : {invalid_produits['produit'].unique().tolist()}"
            )
        
        # Validation quantite > 0
        invalid_qty = df[df["quantite"] <= 0]
        if not invalid_qty.empty:
            logger.error(f"ventes.csv : {len(invalid_qty)} lignes avec quantite <= 0")
            raise ETLValidationError(f"ventes.csv : quantité invalide détectée")
        
        # Validation prix > 0
        invalid_prix = df[df["prix"] <= 0]
        if not invalid_prix.empty:
            logger.error(f"ventes.csv : {len(invalid_prix)} lignes avec prix <= 0")
            raise ETLValidationError(f"ventes.csv : prix invalide détecté")
        
        logger.info("✓ ventes.csv validé")
    
    # =========================================================================
    # VALIDATIONS GÉNÉRIQUES
    # =========================================================================
    
    def _validate_id_column(self, df: pd.DataFrame, column: str, source: str):
        """Valide une colonne ID (entier > 0, non NULL, unique)"""
        # Non NULL
        if df[column].isnull().any():
            raise ETLValidationError(f"{source} : colonne '{column}' contient des valeurs NULL")
        
        # Entier > 0
        if (df[column] <= 0).any():
            raise ETLValidationError(f"{source} : colonne '{column}' contient des valeurs <= 0")
        
        # Unique
        if df[column].duplicated().any():
            duplicates = df[df[column].duplicated()][column].tolist()
            raise ETLValidationError(f"{source} : colonne '{column}' contient des doublons : {duplicates}")
    
    def _validate_email_column(self, df: pd.DataFrame, column: str, source: str):
        """Valide une colonne email (doit se terminer par @mail.com)"""
        for idx, email in df[column].items():
            email_str = str(email).strip().lower()
            if not email_str.endswith(EMAIL_SUFFIX):
                raise ETLValidationError(
                    f"{source} : email '{email}' invalide (doit se terminer par {EMAIL_SUFFIX})"
                )
    
    def _validate_code_column(self, df: pd.DataFrame, column: str, source: str):
        """Valide une colonne code produit (format PXXX)"""
        pattern = re.compile(PRODUCT_CODE_PATTERN)
        for idx, code in df[column].items():
            code_str = str(code).strip().upper()
            if not pattern.match(code_str):
                raise ETLValidationError(
                    f"{source} : code '{code}' invalide (format attendu: PXXX)"
                )
    
    def _validate_prix_column(self, df: pd.DataFrame, column: str, source: str):
        """Valide une colonne prix (numérique > 0)"""
        if (df[column] <= 0).any():
            invalid = df[df[column] <= 0][column].tolist()
            raise ETLValidationError(f"{source} : prix invalides détectés : {invalid}")
    
    def _validate_categorie_column(self, df: pd.DataFrame, column: str, allowed: list, source: str):
        """Valide une colonne catégorie (valeur dans liste autorisée)"""
        # Normaliser les valeurs autorisées pour comparaison insensible à la casse
        allowed_lower = [v.lower() for v in allowed]
        for idx, value in df[column].items():
            value_str = str(value).strip().lower()
            if value_str not in allowed_lower:
                raise ETLValidationError(
                    f"{source} : catégorie '{value}' invalide. Valeurs autorisées : {allowed}"
                )
    
    def _validate_date_column(self, df: pd.DataFrame, column: str, source: str):
        """Valide une colonne date (format YYYY-MM-DD, année >= 1000)"""
        for idx, date_val in df[column].items():
            try:
                date_obj = pd.to_datetime(date_val)
                if date_obj.year < MIN_YEAR:
                    raise ETLValidationError(
                        f"{source} : date '{date_val}' invalide (année < {MIN_YEAR})"
                    )
            except Exception as e:
                raise ETLValidationError(
                    f"{source} : date '{date_val}' invalide (format attendu: YYYY-MM-DD)"
                )
