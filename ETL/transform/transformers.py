"""
Module de transformation des données
"""
import pandas as pd
import logging
import sys
from pathlib import Path
from datetime import datetime

# Ajouter le chemin parent pour les imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from Config.config import DEFAULT_VALUES, NOMS_MOIS, NOMS_JOURS

logger = logging.getLogger(__name__)


class DataTransformer:
    """Classe pour transformer les données sources vers le schéma cible"""
    
    def __init__(self, data: dict):
        """
        Args:
            data: Dictionnaire contenant les DataFrames sources
        """
        self.source_data = data
        self.transformed_data = {}
    
    def transform_all(self) -> dict:
        """
        Applique toutes les transformations
        
        Returns:
            dict: Dictionnaire contenant les DataFrames transformés
        """
        logger.info("========== TRANSFORMATION DES DONNÉES ==========")
        
        # 1. Créer les sous-dimensions
        self.transformed_data["dim_categorie_client"] = self._transform_dim_categorie_client()
        self.transformed_data["dim_ville"] = self._transform_dim_ville()
        self.transformed_data["dim_categorie_produit"] = self._transform_dim_categorie_produit()
        
        # 2. Créer les dimensions principales
        self.transformed_data["dim_client"] = self._transform_dim_client()
        self.transformed_data["dim_produit"] = self._transform_dim_produit()
        self.transformed_data["dim_temps"] = self._transform_dim_temps()
        
        # 3. Créer la table de faits
        self.transformed_data["fait_ventes"] = self._transform_fait_ventes()
        
        logger.info("✓ Transformation terminée")
        return self.transformed_data
    
    # =========================================================================
    # SOUS-DIMENSIONS
    # =========================================================================
    
    def _transform_dim_categorie_client(self) -> pd.DataFrame:
        """Crée DIM_CATEGORIE_CLIENT"""
        logger.info("Transformation DIM_CATEGORIE_CLIENT...")
        
        df = self.source_data["dim_client"].copy()
        
        # Extraire les catégories uniques
        categories = df["categorie_client"].str.strip().str.title().unique()
        
        # Créer le DataFrame
        result = pd.DataFrame({
            "id_categorie_client": range(1, len(categories) + 1),
            "libelle_categorie": categories
        })
        
        logger.info(f"✓ {len(result)} catégories créées")
        return result
    
    def _transform_dim_ville(self) -> pd.DataFrame:
        """Crée DIM_VILLE"""
        logger.info("Transformation DIM_VILLE...")
        
        df = self.source_data["dim_client"].copy()
        
        # Remplacer les valeurs vides par "Inconnu"
        df["ville"] = df["ville"].fillna("").str.strip().str.title()
        empty_count = (df["ville"] == "").sum()
        df.loc[df["ville"] == "", "ville"] = DEFAULT_VALUES["ville"]
        
        if empty_count > 0:
            logger.warning(f"DIM_VILLE : {empty_count} valeur(s) vide(s) remplacée(s) par '{DEFAULT_VALUES['ville']}'")
        
        # Extraire les villes uniques
        villes = df["ville"].unique()
        
        # Créer le DataFrame
        result = pd.DataFrame({
            "id_ville": range(1, len(villes) + 1),
            "nom_ville": villes
        })
        
        logger.info(f"✓ {len(result)} villes créées")
        return result
    
    def _transform_dim_categorie_produit(self) -> pd.DataFrame:
        """Crée DIM_CATEGORIE_PRODUIT"""
        logger.info("Transformation DIM_CATEGORIE_PRODUIT...")
        
        df = self.source_data["dim_produit"].copy()
        
        # Extraire les catégories uniques
        categories = df["categorie"].str.strip().str.title().unique()
        
        # Créer le DataFrame
        result = pd.DataFrame({
            "id_categorie_produit": range(1, len(categories) + 1),
            "libelle_categorie": categories
        })
        
        logger.info(f"✓ {len(result)} catégories créées")
        return result
    
    # =========================================================================
    # DIMENSIONS PRINCIPALES
    # =========================================================================
    
    def _transform_dim_client(self) -> pd.DataFrame:
        """Crée DIM_CLIENT"""
        logger.info("Transformation DIM_CLIENT...")
        
        df = self.source_data["dim_client"].copy()
        dim_cat = self.transformed_data["dim_categorie_client"]
        dim_ville = self.transformed_data["dim_ville"]
        
        # Appliquer les transformations sur les colonnes
        df["nom"] = df["nom"].str.strip().str.title()
        df["prenom"] = df["prenom"].str.strip().str.title()
        df["email"] = df["email"].str.strip().str.lower()
        df["ville"] = df["ville"].fillna("").str.strip().str.title()
        df.loc[df["ville"] == "", "ville"] = DEFAULT_VALUES["ville"]
        df["categorie_client"] = df["categorie_client"].str.strip().str.title()
        
        # Gérer les noms/prénoms vides
        empty_nom = (df["nom"] == "").sum()
        empty_prenom = (df["prenom"] == "").sum()
        df.loc[df["nom"] == "", "nom"] = DEFAULT_VALUES["nom"]
        df.loc[df["prenom"] == "", "prenom"] = DEFAULT_VALUES["prenom"]
        
        if empty_nom > 0:
            logger.warning(f"DIM_CLIENT : {empty_nom} nom(s) vide(s) remplacé(s) par '{DEFAULT_VALUES['nom']}'")
        if empty_prenom > 0:
            logger.warning(f"DIM_CLIENT : {empty_prenom} prénom(s) vide(s) remplacé(s) par '{DEFAULT_VALUES['prenom']}'")
        
        # Lookup FK catégorie
        cat_mapping = dict(zip(dim_cat["libelle_categorie"], dim_cat["id_categorie_client"]))
        df["id_categorie_client"] = df["categorie_client"].map(cat_mapping)
        
        # Lookup FK ville
        ville_mapping = dict(zip(dim_ville["nom_ville"], dim_ville["id_ville"]))
        df["id_ville"] = df["ville"].map(ville_mapping)
        
        # Sélectionner et renommer les colonnes
        result = df[["id", "id_categorie_client", "id_ville", "nom", "prenom", "email"]].copy()
        result = result.rename(columns={"id": "id_client"})
        
        logger.info(f"✓ {len(result)} clients transformés")
        return result
    
    def _transform_dim_produit(self) -> pd.DataFrame:
        """Crée DIM_PRODUIT"""
        logger.info("Transformation DIM_PRODUIT...")
        
        df = self.source_data["dim_produit"].copy()
        dim_cat = self.transformed_data["dim_categorie_produit"]
        
        # Appliquer les transformations
        df["code"] = df["code"].str.strip().str.upper()
        df["designation"] = df["designation"].str.strip()
        df["categorie"] = df["categorie"].str.strip().str.title()
        df["PrixHT"] = df["PrixHT"].round(2)
        
        # Gérer les désignations vides
        empty_designation = (df["designation"] == "").sum()
        df.loc[df["designation"] == "", "designation"] = DEFAULT_VALUES["designation"]
        
        if empty_designation > 0:
            logger.warning(f"DIM_PRODUIT : {empty_designation} désignation(s) vide(s) remplacée(s) par '{DEFAULT_VALUES['designation']}'")
        
        # Lookup FK catégorie
        cat_mapping = dict(zip(dim_cat["libelle_categorie"], dim_cat["id_categorie_produit"]))
        df["id_categorie_produit"] = df["categorie"].map(cat_mapping)
        
        # Sélectionner et renommer les colonnes
        result = df[["code", "id_categorie_produit", "designation", "PrixHT"]].copy()
        result = result.rename(columns={"code": "id_produit", "PrixHT": "prix_ht"})
        
        logger.info(f"✓ {len(result)} produits transformés")
        return result
    
    def _transform_dim_temps(self) -> pd.DataFrame:
        """Crée DIM_TEMPS avec enrichissement"""
        logger.info("Transformation DIM_TEMPS...")
        
        df_temps = self.source_data["dim_temps"].copy()
        df_ventes = self.source_data["ventes"].copy()
        
        # Récupérer toutes les dates (dim_temps + ventes)
        dates_temps = pd.to_datetime(df_temps["date"])
        dates_ventes = pd.to_datetime(df_ventes["date"])
        
        # Union des dates uniques
        all_dates = pd.concat([dates_temps, dates_ventes]).drop_duplicates().sort_values()
        
        # Créer le DataFrame enrichi
        result = pd.DataFrame({"id_temps": all_dates})
        
        # Calculer les attributs temporels
        result["jour"] = result["id_temps"].dt.day
        result["mois"] = result["id_temps"].dt.month
        result["annee"] = result["id_temps"].dt.year
        result["trimestre"] = ((result["mois"] - 1) // 3) + 1
        result["semestre"] = result["mois"].apply(lambda x: 1 if x <= 6 else 2)
        result["nom_mois"] = result["mois"].map(NOMS_MOIS)
        result["nom_jour"] = result["id_temps"].dt.dayofweek.map(NOMS_JOURS)
        result["est_weekend"] = result["id_temps"].dt.dayofweek >= 5
        
        # Formater la date
        result["id_temps"] = result["id_temps"].dt.strftime("%Y-%m-%d")
        
        # Vérifier la cohérence avec les données sources
        dates_added = len(all_dates) - len(dates_temps)
        if dates_added > 0:
            logger.info(f"DIM_TEMPS : {dates_added} date(s) ajoutée(s) depuis ventes.csv")
        
        logger.info(f"✓ {len(result)} dates dans la dimension temps")
        return result
    
    # =========================================================================
    # TABLE DE FAITS
    # =========================================================================
    
    def _transform_fait_ventes(self) -> pd.DataFrame:
        """Crée FAIT_VENTES"""
        logger.info("Transformation FAIT_VENTES...")
        
        df = self.source_data["ventes"].copy()
        
        # Appliquer les transformations
        df["produit"] = df["produit"].str.strip().str.upper()
        df["prix"] = df["prix"].round(2)
        df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
        
        # Renommer les colonnes
        result = df.rename(columns={
            "client": "id_client",
            "produit": "id_produit",
            "date": "id_temps",
            "prix": "prix_vente"
        })
        
        # Sélectionner les colonnes dans le bon ordre
        result = result[["id_vente", "id_client", "id_produit", "id_temps", "quantite", "prix_vente"]]
        
        logger.info(f"✓ {len(result)} ventes transformées")
        return result
    
    def get_transformed_data(self) -> dict:
        """Retourne les données transformées"""
        return self.transformed_data
